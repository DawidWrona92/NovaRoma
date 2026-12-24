"""All buildings of Nova Roma PC from data: check the fit on the game's tiles, render review sheets, bake GLB.

    python tools/painted-rts/buildings.py                         # build all 108 models, report fit and entrances
    python tools/painted-rts/buildings.py --sheets out/buildings  # + one review sheet per nation
    python tools/painted-rts/buildings.py --glb --jobs 4          # + godot/generated/buildings/<nation>/<id>.glb
    python tools/painted-rts/buildings.py --nation franks --only temple,mill --sheets out/x

Recipes: godot/assets/buildings/ (common.json, <nation>.json, styles.json). Footprints and doors come from the 2D game's
catalogue (prototyp/katalog_budynkow.json); 1 tile = 3 m. The generator is Kuznia Assetow (kuznia/, not in git); the
historic modules are on a branch of it for now:
    KUZNIA_REF=nova-roma/generatory-franki bash scripts/fetch_kuznia.sh
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kuznia" / "asset-forge"))

import numpy as np
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from forge.camera import iso2to1  # noqa: E402
from forge.export import render_directions  # noqa: E402
from forge.gen.compound import TILE_M, build_compound, fit_report  # noqa: E402
from forge.gen.decay import add_decay  # noqa: E402
from forge.mesh import compose, rotate_y, translate  # noqa: E402
from forge.scene import Scene  # noqa: E402
from forge.scene_glb import export_scene_glb  # noqa: E402

DATA = ROOT / "godot" / "assets" / "buildings"
NATIONS = ("franks", "saracens", "vikings", "slavs")
NATION_NAMES = {"franks": "Frankowie", "saracens": "Saraceni", "vikings": "Wikingowie", "slavs": "Słowianie"}
WALLS = {"franks": {"style": "stone", "h": 2.4}, "saracens": {"style": "mud", "h": 2.4, "material": "plaster:d3b47e"},
         "vikings": {"style": "palisade", "h": 2.4}, "slavs": {"style": "palisade", "h": 2.7}}
# One model per shape; the game turns it (yaw in degrees) for the other connection masks (1 N, 2 E, 4 S, 8 W).
WALL_SHAPES = {"wall_post": 0, "wall_end": 1, "wall_corner": 3, "wall_straight": 5, "wall_tee": 7, "wall_cross": 15}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def turn_mask(mask: int) -> int:
    """The mask after a +90 degree turn about +Y: north goes west, west south, south east, east north."""
    return ((mask & 1) << 3) | ((mask & 2) >> 1) | ((mask & 4) >> 1) | ((mask & 8) >> 1)


def wall_table() -> dict:
    table = {}
    for name, mask in WALL_SHAPES.items():
        current = mask
        for quarter in range(4):
            table.setdefault(current, {"model": name, "yaw": quarter * 90})
            current = turn_mask(current)
    if sorted(table) != list(range(16)):
        raise ValueError(f"wall shapes do not cover all masks: {sorted(table)}")
    return {str(k): table[k] for k in range(16)}


def resolve_item(item: dict) -> dict:
    """An item may take its parameters from an earlier accepted recipe: "file": "path.json" or "path.json#id"."""
    if "file" not in item:
        return item
    name, _, key = item["file"].partition("#")
    data = load((DATA / name).resolve())
    if key:
        entry = next((b for b in data["buildings"] if b["id"] == key), None)
        if entry is None:
            raise ValueError(f"{item['file']}: no building {key!r}")
        params = {**data["common"], **entry["house"]}
        seed = entry["seed"]
    else:
        params, seed = dict(data["params"]), data["seed"]
    return {**params, "seed": seed, **{k: v for k, v in item.items() if k != "file"}}


def catalogue() -> dict:
    nations = load(ROOT / "prototyp" / "katalog_budynkow.json")["nacje"]
    return {n: {k: v for k, v in nations[n]["budynki"].items() if "@" not in k} for n in NATIONS}


def plan(nation: str) -> list[tuple[str, dict, dict | None]]:
    """[(model id, recipe, catalogue entry)] for every building of a nation, walls and gate included."""
    common, own = load(DATA / "common.json"), load(DATA / f"{nation}.json")
    out = []
    for kind, entry in catalogue()[nation].items():
        if kind == "wall":
            for name, mask in WALL_SHAPES.items():
                out.append((name, {"items": [{"type": "wall_piece", "mask": mask, **WALLS[nation]}]}, entry))
            continue
        if kind == "gate":
            out.append(("gate", {"items": [{"type": "wall_piece", "gate": True, "mask": 10, **WALLS[nation]}]}, entry))
            continue
        recipe = own.get(kind) or common.get(kind)
        if recipe is None:
            raise ValueError(f"{nation}: no recipe for {kind!r}")
        out.append((kind, recipe, entry))
    unused = sorted(set(own) - set(catalogue()[nation]))
    if unused:
        raise ValueError(f"{nation}.json has recipes the game does not know: {unused}")
    return out


def build(nation: str, model: str, recipe: dict, entry: dict, styles: dict) -> Scene:
    data = {"tiles": entry["obrys"], "seed": 1 + sum(map(ord, nation + model)) % 500,
            "items": [resolve_item(i) for i in recipe["items"]]}
    return build_compound(data, styles[nation])


def entrance_gap(scene: Scene, entry: dict) -> float | None:
    """Distance along the wall between the model's door and the door of the 2D game (metres)."""
    door, mine = entry.get("drzwi"), scene.meta.get("entrance")
    if not door or not mine:
        return None
    axis = 1 if door["strona"] in ("E", "W") else 0
    return abs(mine[axis] - (door["y"] if axis else door["x"]) * TILE_M)


def drop_hidden(scene: Scene) -> Scene:
    """Remove what the game camera can never see: faces that look down and lie on the ground (the underside of the yard is half
    of its texture)."""
    for o in scene.objects():
        world = scene.world_mesh(o.id)
        if not len(world.triangles):
            continue
        a, b, c = (world.vertices[world.triangles[:, k]] for k in range(3))
        normal = np.cross(b - a, c - a)
        down = normal[:, 1] < -0.99 * np.linalg.norm(normal, axis=1)
        keep = ~(down & (np.maximum(np.maximum(a[:, 1], b[:, 1]), c[:, 1]) < 0.02))
        if not keep.all():
            o.mesh = replace(o.mesh, triangles=o.mesh.triangles[keep], tri_material=o.mesh.tri_material[keep],
                             tri_part=o.mesh.tri_part[keep], tri_uv=None if o.mesh.tri_uv is None else o.mesh.tri_uv[keep])
    return scene


def lived_in(nation: str, model: str, scene: Scene) -> Scene:
    """Old repairs, weeds and the storm layers (`forge.gen.decay`). Wall pieces repeat side by side: theirs is the shader's."""
    if model.startswith(("wall", "gate")):
        return scene
    return add_decay(scene, seed=1 + sum(map(ord, model + nation)), dry=nation == "saracens")


def bake(nation: str, model: str, texel_scale: float) -> tuple[str, int]:
    """One GLB; its own function so that models bake in parallel processes."""
    styles = load(DATA / "styles.json")
    recipe, entry = next((r, e) for m, r, e in plan(nation) if m == model)
    scene = drop_hidden(lived_in(nation, model, build(nation, model, recipe, entry, styles)))
    path = ROOT / "godot" / "generated" / "buildings" / nation / f"{model}.glb"
    path.parent.mkdir(parents=True, exist_ok=True)
    export_scene_glb(scene, path, style="painted-rts", seed=7, navigation=None, audit="off", pack=True, merge_objects=True,
                     shared_textures=path.parent.parent / "textures",
                     budget={"chain": [{"use": "mesh", "from_px": 0}], "character": {"glb": {"texel_scale": texel_scale}}})
    return f"{nation}/{model}", path.stat().st_size


def person(seed: int = 3) -> Scene:
    from forge.gen.humanoid import animation_scenes, build_humanoid
    skeleton, parts = build_humanoid({"height": 1.75}, seed)
    return animation_scenes(skeleton, parts, "idle")[0]


def render_cell(scene: Scene, figure: Scene | None, px_per_m: float) -> Image.Image:
    shown = Scene()
    shown.add_scene(scene)
    if figure is not None:
        w, d = scene.meta["footprint"]
        door = scene.meta.get("entrance")
        x, z = (door[0] + 0.7, min(door[1] + 0.9, d / 2 - 0.3)) if door else (w / 2 - 0.6, d / 2 - 0.4)
        if door and door[0] > w / 2 - 1.2:
            x, z = min(door[0] + 0.9, w / 2 - 0.3), door[1] + 0.7
        shown.add_scene(figure, translate(x, 0.0, z), prefix="person_")
    frames = render_directions(shown, iso2to1(px_per_m), directions=("sw",), style="painted-rts", seed=7)
    image = Image.fromarray(frames.frames[0].rgba, "RGBA")
    box = image.getbbox()
    return image.crop(box) if box else image


def font(size: int):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def sheet(title: str, cells: list[tuple[str, Image.Image]], path: Path, columns: int = 6, background=(96, 118, 66)) -> None:
    """Cells of one scale, packed row by row with the height of the tallest model of the row."""
    width = max(image.width for _label, image in cells) + 16
    rows = [cells[i:i + columns] for i in range(0, len(cells), columns)]
    heights = [max(image.height for _label, image in row) + 40 for row in rows]
    canvas = Image.new("RGB", (columns * width, 44 + sum(heights)), background)
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 8), title, font=font(24), fill=(255, 250, 225))
    y = 44
    for row, height in zip(rows, heights):
        for column, (label, image) in enumerate(row):
            x = column * width
            canvas.paste(image, (x + (width - image.width) // 2, y + height - image.height - 8), image)
            draw.text((x + 8, y + 4), label, font=font(15), fill=(255, 250, 225))
        y += height
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nation", choices=NATIONS, action="append", help="default: all four")
    ap.add_argument("--only", help="comma-separated model ids")
    ap.add_argument("--sheets", type=Path, help="write review sheets into this folder")
    ap.add_argument("--px-per-m", type=float, default=26.0)
    ap.add_argument("--glb", action="store_true", help="bake GLB into godot/generated/buildings/")
    ap.add_argument("--jobs", type=int, default=1, help="parallel processes for --glb")
    ap.add_argument("--texel-scale", type=float, default=8.0, help="coarseness of a model's own textures (ground, hides); shared tiles are fixed")
    ap.add_argument("--manifest", action="store_true", help="write godot/data/buildings.json")
    args = ap.parse_args(argv)
    if args.manifest and (args.nation or args.only):
        ap.error("--manifest describes every model: use it without --nation / --only")
    styles = load(DATA / "styles.json")
    only = set(args.only.split(",")) if args.only else None
    figure = person() if args.sheets else None
    manifest = {"tile_m": TILE_M, "axes": "x east, z south, y up; the front of a model is +z", "walls": wall_table(), "nations": {}}
    failures = []
    total, started = 0, time.time()
    for nation in args.nation or NATIONS:
        cells = []
        records = manifest["nations"][nation] = {}
        for model, recipe, entry in plan(nation):
            if only and model not in only:
                continue
            scene = lived_in(nation, model, build(nation, model, recipe, entry, styles))
            report = fit_report(scene, entry["obrys"], tolerance=0.35)
            gap = entrance_gap(scene, entry) if not model.startswith(("wall", "gate")) else None
            total += 1
            problems = []
            if not report["triangles"]:
                problems.append("empty model")
            if not report["fits"]:
                problems.append(f"sticks out {report['overhang']:.2f} m beyond {entry['obrys']}")
            if gap is not None and gap > 1.0:
                problems.append(f"door {gap:.2f} m away from the 2D game's door")
            if problems:
                failures.append(f"{nation}/{model}: " + "; ".join(problems))
            records[model] = {"name": entry["nazwa"], "tiles": entry["obrys"], "entrance": scene.meta["entrance"],
                              "size_m": report["size"], "triangles": report["triangles"], "glb": f"generated/buildings/{nation}/{model}.glb"}
            if args.sheets:
                label = f"{entry['nazwa']} · {entry['obrys'][0]}×{entry['obrys'][1]}"
                if model.startswith("wall_"):
                    label = f"Mur: {model[5:]}"
                cells.append((label, render_cell(scene, figure, args.px_per_m)))
        if cells:
            sheet(f"{NATION_NAMES[nation]} — {len(cells)} modeli, jedna skala, 1 pole = 3 m, człowiek 1,75 m", cells,
                  args.sheets / f"{nation}.png")
            print("sheet:", args.sheets / f"{nation}.png")
        print(f"{nation}: {len(records)} models")
    if args.manifest:
        path = ROOT / "godot" / "data" / "buildings.json"
        path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8")
        print("manifest:", path)
    if args.glb:
        textures = ROOT / "godot" / "generated" / "buildings" / "textures"
        shutil.rmtree(textures, ignore_errors=True)         # only the tiles this bake uses
        size = 0
        with ProcessPoolExecutor(max_workers=max(args.jobs, 1)) as pool:
            jobs = [pool.submit(bake, nation, model, args.texel_scale) for nation, records in manifest["nations"].items() for model in records]
            for done, job in enumerate(as_completed(jobs), 1):
                name, bytes_ = job.result()
                size += bytes_
                print(f"glb {done}/{len(jobs)} {name} {bytes_ / 1e6:.1f} MB", flush=True)
        pictures = sum(f.stat().st_size for f in textures.glob("*.png"))
        print(f"glb total {size / 1e6:.0f} MB + wspólne tekstury {pictures / 1e6:.1f} MB")
    print(f"built {total} models in {time.time() - started:.0f} s; {len(failures)} with problems")
    for line in failures:
        print("  " + line)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

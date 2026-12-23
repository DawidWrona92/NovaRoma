"""Bake distinct Frankish rural buildings, a review sheet and fitted floor plans."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kuznia" / "asset-forge"))

from forge.camera import OrthoCamera
from forge.gen.prop_library import prop_axe, prop_basket, prop_bed, prop_bucket, prop_shovel, prop_table
from forge.gen.props import build_stump_axe, build_wattle_fence, build_woodpile
from forge.gen.rural import build_hide_rack, build_processing_table, build_seedling_bed, build_thatched_hut, build_work_shelter
from forge.mesh import compose, rotate_y, rotate_z, translate
from forge.render import render_scene
from forge.scene import Scene
from forge.scene_glb import export_scene_glb

BUILDERS = {
    "hide_rack": build_hide_rack, "seedling_bed": build_seedling_bed, "shelter": build_work_shelter,
    "woodpile": build_woodpile, "stump_axe": build_stump_axe, "wattle_fence": build_wattle_fence,
    "axe": prop_axe, "shovel": prop_shovel, "basket": prop_basket, "bucket": prop_bucket,
    "processing_table": build_processing_table,
}


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def overlaps(a, b):
    return all(lo < other_hi - 1e-6 and other_lo < hi - 1e-6
               for lo, hi, other_lo, other_hi in zip(a[0], a[1], b[0], b[1]))


def furnish(hut, seed):
    p = hut.meta["params"]
    half_w, half_d = p["width"] / 2 - p["wall_t"], p["depth"] / 2 - p["wall_t"]
    floor_y = hut.get("floor_0_0").mesh.bounds()[1][1] + p["plinth"]
    furniture = [
        ("Łóżko", prop_bed(seed=seed, width=0.86, length=1.90), (-half_w + 0.58, -half_d + 1.12), "bed_"),
        ("Stół", prop_table("camp", seed), (half_w - 0.84, -half_d + 0.64), "table_"),
    ]
    bounds = []
    for label, item, (x, z), prefix in furniture:
        low, high = item.bounds()[:, [0, 2]] + [x, z]
        if not (-half_w < low[0] and high[0] < half_w and -half_d < low[1] and high[1] < half_d):
            raise ValueError(f"{label} does not fit inside the walls")
        bounds.append((label, (low, high)))
        hut.add_scene(item, translate(x, floor_y, z), prefix=prefix)
    # The bed and table flank a central aisle, with a cross-aisle along the entrance.
    gap = bounds[1][1][0][0] - bounds[0][1][1][0]
    front_clear = half_d - max(item[1][1][1] for item in bounds)
    if gap < 0.8 or front_clear < 0.8 or overlaps(bounds[0][1], bounds[1][1]):
        raise ValueError("The bed and table need a clear route at least 0.80 m wide")
    return half_w, half_d, gap, front_clear, bounds


def build_workyard(common, recipe):
    house = {**common, **recipe["house"]}
    seed = recipe["seed"]
    hut = build_thatched_hut(house, seed)
    plan = furnish(hut, seed)
    door = hut.meta["entrance"]
    x, z = door["door_at"]
    dx, dz = door["dir"]
    inside = (
        (min(x, x - 1.0 * dx) - 0.4 * abs(dz), min(z, z - 1.0 * dz) - 0.4 * abs(dx)),
        (max(x, x - 1.0 * dx) + 0.4 * abs(dz), max(z, z - 1.0 * dz) + 0.4 * abs(dx)),
    )
    if door["width"] < 0.8 or any(overlaps(bounds, inside) for _, bounds in plan[4]):
        raise ValueError(f"{recipe['id']}: furniture narrows the passage through the door")
    aisle = (
        (min(x, x + 2.7 * dx) - 0.48 * abs(dz), min(z, z + 2.7 * dz) - 0.48 * abs(dx)),
        (max(x, x + 2.7 * dx) + 0.48 * abs(dz), max(z, z + 2.7 * dz) + 0.48 * abs(dx)),
    )
    yard = Scene()
    yard.add_scene(hut, prefix="hut_")
    for i, prop in enumerate(recipe["props"]):
        kind = prop["kit"]
        params = dict(prop.get("params", {}))
        if kind != "hide_rack":
            params["seed"] = seed + i
        x, z = prop["at"]
        prefix = f"{kind}_{i}_"
        transform = compose(translate(x, 0, z), rotate_y(prop.get("yaw", 0)), rotate_z(prop.get("roll", 0)))
        yard.add_scene(BUILDERS[kind](**params), transform, prefix=prefix)
        for obj in yard.objects():
            if obj.id.startswith(prefix) and obj.semantic != "roof":
                lo, hi = yard.coarse_world_bounds(obj.id)
                if overlaps((lo[[0, 2]], hi[[0, 2]]), aisle):
                    raise ValueError(f"{recipe['id']}: {obj.id} intrudes into the entrance aisle")
    return yard, door, plan


def draw_plan(draw, at, door, plan):
    x0, y0 = at
    half_w, half_d, gap, front, furniture = plan
    scale = 73
    def point(x, z):
        return x0 + x * scale, y0 + z * scale
    draw.rectangle((*point(-half_w, -half_d), *point(half_w, half_d)), fill="#d8cb9f", outline="#77644b", width=5)
    for label, (low, high) in furniture:
        draw.rectangle((*point(*low), *point(*high)), fill="#877052", outline="#614c37", width=2)
        draw.text(point(*(low + 0.08)), label, font=font(16), fill="white")
    x, z = door["door_at"]
    dx, dz = door["dir"]
    x = dx * half_w if dx else x
    z = dz * half_d if dz else z
    aw = door["width"] * 0.5
    draw.line((point(x - aw * dz, z - aw * dx), point(x + aw * dz, z + aw * dx)), width=6, fill="#8ab06c")
    draw.text(point(-half_w, half_d + 0.26), f"Wnętrze {2*half_w:.2f} × {2*half_d:.2f} m", fill="white", font=font(19))
    draw.text(point(-half_w, half_d + 0.59), f"Między meblami {gap:.2f} m · pas poprzeczny {front:.2f} m",
              fill="white", font=font(16))


def main():
    config = json.loads((ROOT / "godot/assets/franks/rural_workyards.json").read_text())
    output = ROOT / "out/franks/workyards"
    output.mkdir(parents=True, exist_ok=True)
    w, h = 600, 460
    board = Image.new("RGB", (3 * (w + 10) + 10, 2 * (h + 44) + 10), "#313931")
    draw = ImageDraw.Draw(board)
    plans = Image.new("RGB", (3 * (w + 10) + 10, 490), "#313931")
    plan_draw = ImageDraw.Draw(plans)
    for i, building in enumerate(config["buildings"]):
        yard, door, plan = build_workyard(config["common"], building)
        center = yard.bounds().mean(axis=0)
        for row, angle in enumerate((37, 320)):
            camera = OrthoCamera(angle, 32, 56, (w, h), tuple(center))
            shot = render_scene(yard, camera, style="painted-rts", seed=building["seed"],
                                use_lights=False, reflections=False).image()
            x, y = 10 + i * (w + 10), row * (h + 44)
            board.paste(shot, (x, y + 39))
            if row == 0:
                draw.text((x, y + 8), building["label"], fill="white", font=font(22))
        if building["id"] == "hunter":
            detail_camera = OrthoCamera(70, 18, 178, (760, 460), (3.15, 1.04, 1.50))
            detail = render_scene(yard, detail_camera, style="painted-rts", seed=building["seed"],
                                  use_lights=False, reflections=False).image()
            detail.save(output / "stanowisko-mysliwego.png")
        center_x = (w + 10) * i + w / 2 + 10
        plan_draw.text((center_x - w / 2 + 10, 15), building["label"], fill="white", font=font(24))
        draw_plan(plan_draw, (center_x, 207), door, plan)
        path = ROOT / "godot/generated" / f"franks_{building['id']}.glb"
        path.parent.mkdir(exist_ok=True)
        report = export_scene_glb(yard, path, style="painted-rts", seed=building["seed"], navigation=None,
                                  budget={"chain": [{"use": "mesh", "from_px": 0}], "character": {"glb": {"texel_scale": 2.6}}})
        print(f"{path.name} — {report['triangles_written']} triangles, layout {plan[:4]}", flush=True)
    board.save(output / "trzy-chaty.png")
    plans.save(output / "rzuty-wnetrz.png")


if __name__ == "__main__":
    main()

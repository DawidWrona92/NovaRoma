"""Wypieka dwa warianty tej samej sceny oraz sprite i GLB Painted RTS."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--skills", type=Path, default=ROOT / "kuznia")
    parser.add_argument("--out", type=Path, default=ROOT / "out/painted-rts")
    parser.add_argument("--mode", choices=["2d", "glb", "both"], default="both")
    args = parser.parse_args()
    sys.path.insert(0, str(args.skills.resolve() / "asset-forge"))

    from forge import iso2to1, render_directions, save_atlas
    from forge.gen.compose import compose_scene
    from forge.gen.humanoid import animation_scenes, build_humanoid
    from forge.render import render_scene
    from forge.scene_glb import export_scene_glb
    from forge.style import load_style

    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    recipe = json.loads((ROOT / "godot/assets/painted_reference.json").read_text(encoding="utf-8"))
    review = recipe.pop("review")
    ppm = review["ppm"]
    composition = compose_scene(recipe, progress=True)
    skel, parts = build_humanoid({
        "height": 1.75, "detail": 1.1, "hair_style": "short",
        "outfit": {"top": (119, 127, 66), "bottom": (110, 83, 55)},
    }, 41)
    person = animation_scenes(skel, parts, "idle")[0]
    composition.place_character(person, *review["person"], yaw=20, name="villager")

    if args.mode != "glb":
        key = load_style("painted-rts").light_dir(iso2to1(ppm))
        for zoom in (1, review["far"]):
            camera = replace(iso2to1(ppm * zoom, (review["width"], review["height"])), target=tuple(review["target"]))
            for name in ("neutral", "painted-rts"):
                view = render_scene(composition.scene, camera, style=name, light_dir=key,
                                    seed=recipe["seed"], use_lights=False, fx=False, reflections=False)
                suffix = "near" if zoom == 1 else "far"
                view.image().save(out / f"{name}-{suffix}.png")
        atlas = render_directions(person, iso2to1(ppm), directions=["sw"], style="painted-rts", light_dir=key)
        save_atlas(atlas, out / "sprite", "villager", "character", {"seed": 41})
    if args.mode != "2d":
        glb = ROOT / "godot/generated/painted_reference.glb"
        glb.parent.mkdir(exist_ok=True)
        report = export_scene_glb(
            composition, glb, style="painted-rts", navigation=None, seed=recipe["seed"],
            budget={"chain": [{"use": "mesh", "from_px": 0}], "character": {"glb": {"texel_scale": 2.3}}})
        print(glb, report["triangles_written"], "triangles")


if __name__ == "__main__":
    main()

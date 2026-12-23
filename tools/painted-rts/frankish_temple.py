"""Wypiek referencyjnego kościoła karolińskiego do Godota i kadrów do oceny."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kuznia" / "asset-forge"))

from forge.camera import OrthoCamera
from forge.gen.chapel import build_stone_chapel
from forge.render import render_scene
from forge.scene_glb import export_scene_glb


def main():
    review = json.loads((ROOT / "godot/assets/franks/temple.json").read_text())
    scene = build_stone_chapel(review["params"], review["seed"])
    output = ROOT / "out/franks/temple"
    output.mkdir(parents=True, exist_ok=True)
    width, height = 620, 490
    sheet = Image.new("RGB", (2 * width + 30, 2 * (height + 45) + 10), "#313931")
    text = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 21)
    except OSError:
        font = ImageFont.load_default(size=21)
    for i, (angle, caption) in enumerate(((60, "Wejście i nawa"), (120, "Apsyda i nawa"),
                                          (240, "Apsyda od drugiej strony"), (300, "Wieża wejściowa"))):
        camera = OrthoCamera(angle, 30, 55, (width, height), (0, 2.7, -0.35))
        frame = render_scene(scene, camera, style="painted-rts", seed=review["seed"],
                             use_lights=False, reflections=False).image()
        x, y = (10 + (width + 10) * (i % 2), (height + 45) * (i // 2))
        sheet.paste(frame, (x, y + 39))
        text.text((x, y + 7), caption, font=font, fill="white")
    sheet.save(output / "cztery-widoki.png")

    glb = ROOT / "godot/generated/franks_temple.glb"
    glb.parent.mkdir(exist_ok=True)
    report = export_scene_glb(scene, glb, style="painted-rts", seed=review["seed"], navigation=None,
                              budget={"chain": [{"use": "mesh", "from_px": 0}], "character": {"glb": {"texel_scale": 2.6}}})
    print(f"{glb} — {report['triangles_written']} triangles")


if __name__ == "__main__":
    main()

"""Wypiek frankońskiej chaty z przepisem Kuźni i porównaniem ryglówki."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kuznia" / "asset-forge"))

from forge.camera import OrthoCamera
from forge.gen.architecture import build_house
from forge.render import render_scene
from forge.scene_glb import export_scene_glb
from forge.style import load_style


def main():
    out = ROOT / "out/franks/hut"
    out.mkdir(parents=True, exist_ok=True)
    review = json.loads((ROOT / "godot/assets/franks/hut.json").read_text())
    previous = json.loads((ROOT / "godot/assets/painted_reference.json").read_text())
    seed = review["seed"]
    before = build_house(previous["items"][0]["params"], seed)
    after = build_house(review["params"], seed)
    style = load_style("painted-rts")

    w, h = 480, 510
    sheet = Image.new("RGB", (w * 2 + 30, h + 70), "#313931")
    label = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 22)
    except OSError:
        font = ImageFont.load_default(size=22)
    for column, (name, house) in enumerate((("Przed", before), ("Po", after))):
        camera = OrthoCamera(45, 30, 52, (w, h), (0, 2.9, 0))
        image = render_scene(house, camera, style=style, seed=seed, use_lights=False, fx=False, reflections=False).image()
        x = column * (w + 10) + 10
        sheet.paste(image, (x, 48))
        label.text((x, 12), name, font=font, fill="white")
    sheet.save(out / "przed-po.png")
    original = out / "original-hut.png"
    if original.is_file():
        comparison = Image.new("RGB", (3 * w + 40, h + 70), "#313931")
        comparison.paste(Image.open(original), (10, 48))
        comparison.paste(sheet, (w + 10, 0))
        ImageDraw.Draw(comparison).text((10, 12), "Oryginalna Nova Roma", font=font, fill="white")
        comparison.save(out / "porownanie.png")

    views = Image.new("RGB", (w * 2 + 30, (h + 44) * 2 + 10), "#313931")
    label = ImageDraw.Draw(views)
    for i, (angle, name) in enumerate(((45, "Front i bok"), (135, "Tył i bok"), (225, "Tył i drugi bok"), (315, "Front i drugi bok"))):
        camera = OrthoCamera(angle, 30, 52, (w, h), (0, 2.9, 0))
        image = render_scene(after, camera, style=style, seed=seed, use_lights=False, fx=False, reflections=False).image()
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 44)
        views.paste(image, (x, y + 34))
        label.text((x, y + 5), name, font=font, fill="white")
    views.save(out / "cztery-widoki.png")

    glb = ROOT / "godot/generated/franks_hut.glb"
    glb.parent.mkdir(exist_ok=True)
    export_scene_glb(after, glb, style=style, seed=seed, navigation=None,
                     budget={"chain": [{"use": "mesh", "from_px": 0}], "character": {"glb": {"texel_scale": 2.3}}})
    print(glb)


if __name__ == "__main__":
    main()

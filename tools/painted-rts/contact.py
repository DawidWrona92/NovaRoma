"""Składa dwa kadry porównawcze. Wejściowe obrazy pochodzą z rendererów gry i Kuźni."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("out/painted-rts")
    columns = (
        ("original", "Oryginalna Nova Roma"),
        ("neutral", "Kuźnia · neutral"),
        ("painted-rts", "Kuźnia · Painted RTS"),
    )
    for zoom in ("near", "far"):
        first = Image.open(folder / f"original-{zoom}.png")
        w, h = first.size
        margin, title = 14, 56
        sheet = Image.new("RGB", (len(columns) * (w + margin) + margin, h + title + margin), "#242a24")
        draw = ImageDraw.Draw(sheet)
        font = ImageFont.load_default(size=24)
        for col, (renderer, name) in enumerate(columns):
            with Image.open(folder / f"{renderer}-{zoom}.png") as shot:
                if shot.size != first.size:
                    raise ValueError(f"Różne rozmiary obrazów dla {zoom}")
                x = margin + col * (w + margin)
                sheet.paste(shot, (x, title))
                draw.text((x + 3, 14), name, fill="#eee7d7", font=font)
        sheet.save(folder / f"porownanie-{zoom}.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    main()

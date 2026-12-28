#!/usr/bin/env python3
"""Put the plate render beside four of its maps. Needs Pillow.

    python make_sheet.py --textures out/panel --render out/render/panel.png --out out/sheet.jpg
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

MAPS = (("panel_BaseColor.png", "Base colour, sRGB"), ("panel_Roughness.png", "Roughness, Non-Color"),
        ("panel_Metallic.png", "Metallic, Non-Color"), ("panel_Normal_GL.png", "Normal (OpenGL), Non-Color"))


def make(textures: Path, render: Path, out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    canvas = Image.new("RGB", (960, 450), (14, 16, 20))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=13)
    canvas.paste(Image.open(render).convert("RGB").resize((560, 420)), (0, 0))
    for index, (name, label) in enumerate(MAPS):
        x, y = 564 + (index % 2) * 200, (index // 2) * 214
        canvas.paste(Image.open(textures / name).convert("RGB").resize((192, 192)), (x, y + 4))
        draw.text((x, y + 198), label, font=font, fill=(200, 206, 218))
    draw.text((8, 428), "Test set from make_textures.py, loaded by load_texture_set.py, rendered in Blender",
              font=font, fill=(200, 206, 218))
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=90, optimize=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--textures", type=Path, default=Path("out/panel"))
    parser.add_argument("--render", type=Path, default=Path("out/render/panel.png"))
    parser.add_argument("--out", type=Path, default=Path("out/sheet.jpg"))
    args = parser.parse_args(argv)
    try:
        make(args.textures, args.render, args.out)
    except ImportError:
        print("error: Pillow is required: python -m pip install pillow", file=sys.stderr)
        return 2
    except OSError as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

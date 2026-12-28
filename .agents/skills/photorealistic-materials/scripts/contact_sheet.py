#!/usr/bin/env python3
"""Assemble labelled images into one sheet from a folder holding manifest.json.

    python contact_sheet.py out/balls --out out/sheet.jpg --columns 5 --title "Look development"

manifest.json: {"items": [{"file": "a.png", "label": "...", "detail": "..."}]}. Needs Pillow.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def build(folder: Path, out: Path, columns: int = 5, cell: int = 300, title: str = "") -> tuple[int, int]:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        raise SystemExit("error: Pillow is required: python -m pip install pillow")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    items = manifest["items"]
    if not items:
        raise ValueError("manifest has no items")
    columns = min(columns, len(items))
    rows = (len(items) + columns - 1) // columns
    label_size, detail_size = max(11, min(18, round(cell / 16))), max(9, min(13, round(cell / 21)))
    label_height, head = label_size + detail_size + 18, 40 if title else 0
    first = Image.open(folder / items[0]["file"])
    height = round(cell * first.height / first.width)
    sheet = Image.new("RGB", (columns * cell, head + rows * (height + label_height)), (14, 16, 20))
    draw = ImageDraw.Draw(sheet)
    big, small = ImageFont.load_default(size=label_size), ImageFont.load_default(size=detail_size)
    if title:
        draw.text((12, 10), title, font=big, fill=(240, 243, 248))
    for index, item in enumerate(items):
        x = (index % columns) * cell
        y = head + (index // columns) * (height + label_height)
        image = Image.open(folder / item["file"]).convert("RGB").resize((cell, height), Image.LANCZOS)
        sheet.paste(image, (x, y))
        draw.text((x + 8, y + height + 6), item.get("label", item["file"]), font=big, fill=(240, 243, 248))
        draw.text((x + 8, y + height + label_size + 11), item.get("detail", ""), font=small, fill=(150, 160, 178))
    out.parent.mkdir(parents=True, exist_ok=True)
    options = {"quality": 90, "optimize": True} if out.suffix.lower() in (".jpg", ".jpeg") else {"optimize": True}
    sheet.save(out, **options)
    return sheet.size


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--columns", type=int, default=5)
    parser.add_argument("--cell", type=int, default=300, help="cell width in pixels")
    parser.add_argument("--title", default="")
    args = parser.parse_args(argv)
    try:
        width, height = build(args.folder, args.out, args.columns, args.cell, args.title)
    except (OSError, ValueError, KeyError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    print(f"wrote {args.out} ({width}x{height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

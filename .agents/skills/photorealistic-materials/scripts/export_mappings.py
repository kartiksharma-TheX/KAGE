#!/usr/bin/env python3
"""Write each preset as glTF 2.0 material JSON, Three.js parameters or a Markdown summary.

    python export_mappings.py --format markdown
    python export_mappings.py --format three --presets my.json --only rubber --out materials.three.json
    python export_mappings.py --format gltf

Colours are linear. In Three.js set them with setRGB(r, g, b, THREE.LinearSRGBColorSpace).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import materials_core as core  # noqa: E402

COLUMNS = ("color", "metalness", "roughness")


def number(value) -> str:
    if isinstance(value, list):
        return " ".join(f"{v:.3g}" for v in value)
    return f"{value:.3g}"


def markdown(presets: dict) -> str:
    lines = ["| Preset | color (linear) | metalness | roughness | Other MeshPhysicalMaterial values | glTF extensions |",
             "|---|---|---|---|---|---|"]
    for name, preset in presets.items():
        params = core.three_material(name, preset)
        other = ", ".join(f"{k} {number(v)}" for k, v in params.items() if k not in (*COLUMNS, "name"))
        ext = core.gltf_material(name, preset).get("extensions", {})
        names = ", ".join(k.replace("KHR_materials_", "") for k in ext)
        lines.append(f"| `{name}` | {number(params['color'])} | {number(params['metalness'])} | "
                     f"{number(params['roughness'])} | {other or 'none'} | {names or 'core only'} |")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0], epilog=__doc__.split("\n", 2)[2],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--format", choices=("markdown", "gltf", "three"), default="markdown")
    parser.add_argument("--presets", type=Path, default=core.PRESETS)
    parser.add_argument("--only", nargs="+", help="material names")
    parser.add_argument("--out", type=Path, help="write here instead of printing")
    args = parser.parse_args(argv)
    try:
        presets = core.load_presets(args.presets)
        if args.only:
            presets = {n: presets[n] for n in args.only}
    except KeyError as missing:
        print(f"error: no material named {missing}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    if args.format == "markdown":
        text = markdown(presets)
    else:
        convert = core.gltf_material if args.format == "gltf" else core.three_material
        text = json.dumps([convert(n, m) for n, m in presets.items()], indent=2) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

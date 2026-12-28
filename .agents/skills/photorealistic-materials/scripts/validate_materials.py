#!/usr/bin/env python3
"""Check base colour, metallic, roughness, IOR and layer values for physical plausibility.

    python validate_materials.py                          the bundled presets
    python validate_materials.py my_materials.json        a preset file in the same format
    python validate_materials.py asset.glb --json         factors inside a glTF 2.0 file
    python validate_materials.py asset.glb --classes my_materials.json
    python validate_materials.py presets.json --target realtime --strict

Exit code 0: no errors (and no warnings with --strict). 1: findings. 2: the file cannot be read.
For glTF files only the factors are checked; check texture pixels with check_textures.py.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import materials_core as core  # noqa: E402
import patch_gltf  # noqa: E402


def load(path: Path, known: dict | None = None) -> tuple[dict, list[dict]]:
    """Return (materials by name, extra findings). `known` presets supply classes for glTF materials."""
    notes: list[dict] = []
    if path.suffix.lower() in (".glb", ".gltf"):
        document, _ = patch_gltf.read(path)
        materials = {}
        for index, entry in enumerate(document.get("materials", [])):
            name = entry.get("name") or f"material_{index}"
            converted = core.from_gltf(entry)
            if name in (known or {}):  # glTF has no class: a black screen is not a failed black plastic
                converted["class"] = known[name]["class"]
            materials[name] = converted
            if converted["textured"]:
                notes.append({"level": "info", "material": name, "code": "textured",
                              "message": f"{', '.join(converted['textured'])} present: factors multiply the texture, "
                                         "so value ranges here say little; run check_textures.py on the images"})
            elif "roughnessFactor" not in entry.get("pbrMetallicRoughness", {}):
                notes.append({"level": "warn", "material": name, "code": "default-roughness",
                              "message": "roughnessFactor is absent, so it is 1.0; Blender writes this when a "
                                         "procedural node drove Roughness"})
        return materials, notes
    return core.load_presets(path), notes


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0], epilog=__doc__.split("\n", 2)[2],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", type=Path, nargs="?", default=core.PRESETS, help="preset .json, .gltf or .glb")
    parser.add_argument("--classes", type=Path, default=core.PRESETS,
                        help="preset file giving the class of glTF materials by name")
    parser.add_argument("--target", choices=("offline", "realtime"), default="offline",
                        help="realtime adds mobile aliasing and cost checks")
    parser.add_argument("--strict", action="store_true", help="warnings fail too")
    parser.add_argument("--json", action="store_true", help="machine-readable report")
    args = parser.parse_args(argv)
    try:
        materials, findings = load(args.file, core.load_presets(args.classes))
    except (OSError, ValueError) as problem:
        print(f"error: {args.file.name}: {problem}", file=sys.stderr)
        return 2
    if not materials:
        print("error: the file has no materials", file=sys.stderr)
        return 2
    for name, material in materials.items():
        found = core.check_material(name, material, args.target)
        if "textured" in material and material["textured"]:
            found = [f for f in found if f["level"] == "info"]
        findings.extend(found)
    errors = sum(f["level"] == "error" for f in findings)
    warnings = sum(f["level"] == "warn" for f in findings)
    failed = errors > 0 or (args.strict and warnings > 0)
    if args.json:
        print(json.dumps({"materials": len(materials), "errors": errors, "warnings": warnings,
                          "findings": findings}, indent=2))
    else:
        for f in findings:
            print(f"{f['level']:5}  {f['material']}: [{f['code']}] {f['message']}")
        print(f"{len(materials)} material(s), {errors} error(s), {warnings} warning(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Recognise the maps in a PBR texture set by file name and say how each must be read.

    python texture_sets.py path/to/folder [--json]

Imported by load_texture_set.py (Blender) and check_textures.py. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

EXTENSIONS = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".tga", ".webp")

# role -> (file-name words, Blender colour space)
ROLES = {
    "base_color": (("basecolor", "basecolour", "albedo", "diffuse", "diff", "color", "col"), "sRGB"),
    "metallic": (("metallic", "metalness", "metal"), "Non-Color"),
    "roughness": (("roughness", "rough"), "Non-Color"),
    "gloss": (("glossiness", "gloss"), "Non-Color"),
    "normal": (("normal", "normalgl", "normaldx", "nor", "nrm"), "Non-Color"),
    "ao": (("ambientocclusion", "occlusion", "ao"), "Non-Color"),
    "orm": (("orm", "arm", "occlusionroughnessmetallic"), "Non-Color"),
    "height": (("height", "displacement", "disp"), "Non-Color"),
    "emission": (("emission", "emissive", "emit"), "sRGB"),
    "alpha": (("opacity", "alpha"), "Non-Color"),
}


NOT_MAPS = {"preview", "thumb", "thumbnail", "render", "sphere"}
JOINED = {"basecolor", "basecolour", "ambientocclusion", "normalgl", "normaldx", "directx", "opengl",
          "occlusionroughness", "occlusionroughnessmetallic", "metallicroughness"}


def words(stem: str) -> list[str]:
    """'SteelBaseColor-2k' -> ['steel', 'basecolor', '2k']; splits camel case, joins two-word role names."""
    parts = [p.lower() for p in re.split(r"[\s_.\-]+|(?<=[a-z0-9])(?=[A-Z])", stem) if p]
    joined = []
    for part in parts:
        if joined and joined[-1] + part in JOINED:
            joined[-1] += part
        else:
            joined.append(part)
    return joined


def classify(name: str) -> dict | None:
    """Return {role, colour_space, convention} for a texture file name, or None."""
    path = Path(name)
    if path.suffix.lower() not in EXTENSIONS:
        return None
    tokens = words(path.stem)
    if NOT_MAPS & set(tokens):
        return None
    for token in reversed(tokens):  # the role is normally near the end; the material name comes first
        for role, (keys, space) in ROLES.items():
            if token in keys:
                if path.suffix.lower() == ".exr" and space == "sRGB":
                    space = "Linear Rec.709"
                convention = None
                if role == "normal":
                    if token == "normaldx" or "dx" in tokens or "directx" in tokens:
                        convention = "DIRECTX"
                    elif token == "normalgl" or "gl" in tokens or "opengl" in tokens:
                        convention = "OPENGL"
                return {"role": role, "colour_space": space, "convention": convention}
    return None


def scan(folder: Path) -> dict:
    """Map role -> {path, colour_space, convention}. Raises on two files claiming one role."""
    found: dict = {}
    unknown = []
    for path in sorted(Path(folder).iterdir(), key=lambda p: p.name.lower()):
        if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
            continue
        info = classify(path.name)
        if info is None:
            unknown.append(path.name)
            continue
        role = info.pop("role")
        if role in found:
            previous = found[role]
            if role == "normal" and {info["convention"], previous["convention"]} == {"OPENGL", "DIRECTX"}:
                if info["convention"] == "OPENGL":
                    found[role] = {"path": path, **info}
                continue
            raise ValueError(f"two files claim {role}: {previous['path'].name} and {path.name}")
        found[role] = {"path": path, **info}
    return {"maps": found, "unrecognised": unknown}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = scan(args.folder)
    except (OSError, ValueError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    maps = {role: {"file": info["path"].name, "colour_space": info["colour_space"],
                   "normal_convention": info["convention"]} for role, info in result["maps"].items()}
    if args.json:
        print(json.dumps({"maps": maps, "unrecognised": result["unrecognised"]}, indent=2))
    else:
        for role, info in maps.items():
            extra = f"  {info['normal_convention']}" if info["normal_convention"] else ""
            print(f"{role:11} {info['colour_space']:14} {info['file']}{extra}")
        for name in result["unrecognised"]:
            print(f"{'?':11} {'':14} {name}")
    return 0 if maps else 1


if __name__ == "__main__":
    sys.exit(main())

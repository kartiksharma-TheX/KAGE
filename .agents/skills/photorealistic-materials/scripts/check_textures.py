#!/usr/bin/env python3
"""Check the pixels of a PBR texture set: value ranges, metallic purity, roughness variation, normals.

    python check_textures.py path/to/folder [--json] [--strict]

Needs numpy and Pillow. Reads PNG, JPEG, TIFF, TGA and WebP (not EXR). Base colour is assumed to be
sRGB encoded, data maps linear. A base colour pixel counts as metal where the metallic map is over 0.5.
Exit code 0: clean. 1: errors (or warnings with --strict). 2: the set cannot be read.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import materials_core as core  # noqa: E402
import texture_sets  # noqa: E402


def _imports():
    try:
        import numpy
        from PIL import Image
    except ImportError as missing:
        raise SystemExit(f"error: {missing.name} is required: python -m pip install numpy pillow")
    return numpy, Image


def read(path: Path):
    """Array in 0..1, shape (h, w, channels), at the file's own bit depth."""
    np, Image = _imports()
    image = Image.open(path)
    if image.mode == "P":
        image = image.convert("RGBA")
    data = np.asarray(image)
    if data.ndim == 2:
        data = data[..., None]
    elif data.shape[-1] == 2:  # grey with alpha
        data = data[..., :1]
    scale = 1.0 if image.mode == "F" else 65535.0 if image.mode.startswith("I") else 255.0
    return data.astype(np.float64) / scale


def check_set(folder: Path) -> list[dict]:
    np, _ = _imports()
    scanned = texture_sets.scan(folder)
    maps = scanned["maps"]
    if not maps:
        raise ValueError("no recognisable texture maps in this folder")
    out: list[dict] = []

    def add(level, role, message):
        out.append({"level": level, "map": role, "message": message})

    for name in scanned["unrecognised"]:
        add("warn", "?", f"{name}: role not recognised; rename it (see texture_sets.py)")
    data = {role: read(info["path"]) for role, info in maps.items() if info["path"].suffix.lower() != ".exr"}
    sizes = {role: (a.shape[1], a.shape[0]) for role, a in data.items()}
    if len(set(sizes.values())) > 1:
        add("warn", "all", f"maps differ in size: {sizes}")
    for role, (w, h) in sizes.items():
        if w & (w - 1) or h & (h - 1):
            add("warn", role, f"{w}x{h} is not a power of two; real-time mipmapping and KTX2 prefer it")

    metallic = None
    if "metallic" in data:
        metallic = data["metallic"][..., 0]
    elif "orm" in data:
        metallic = data["orm"][..., 2]
    if metallic is not None:
        mid = float(np.mean((metallic > 0.1) & (metallic < 0.9)))
        if mid > 0.05:
            add("warn", "metallic", f"{mid:.1%} of pixels are between metal and dielectric; keep grey to mask edges")

    if "base_color" in data:
        rgb = data["base_color"][..., :3]
        if rgb.shape[-1] == 1:
            rgb = np.repeat(rgb, 3, axis=-1)
        linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        lum = linear @ np.array([0.2126, 0.7152, 0.0722])
        metal = np.zeros(lum.shape, bool)
        if metallic is not None:  # nearest-neighbour lookup, as the maps may differ in size
            rows = np.arange(lum.shape[0]) * metallic.shape[0] // lum.shape[0]
            cols = np.arange(lum.shape[1]) * metallic.shape[1] // lum.shape[1]
            metal = metallic[rows][:, cols] > 0.5
        for label, mask, low, high in (("dielectric", ~metal, core.DIELECTRIC_HARD_MIN, core.DIELECTRIC_HARD_MAX),
                                       ("metal", metal, core.METAL_HARD_MIN, 1.0)):
            if mask.mean() < 0.001:
                continue
            below = float(np.mean(lum[mask] < low - 0.0005))
            above = float(np.mean(lum[mask] > high + 0.0005))
            if below > 0.02:
                add("error" if below > 0.25 else "warn", "base_color",
                    f"{below:.1%} of {label} pixels are under sRGB {round(core.linear_to_srgb(low) * 255)}")
            if above > 0.02:
                add("error" if above > 0.25 else "warn", "base_color",
                    f"{above:.1%} of {label} pixels are over sRGB {round(core.linear_to_srgb(high) * 255)}")

    rough = None
    if "roughness" in data:
        rough = data["roughness"][..., 0]
    elif "orm" in data:
        rough = data["orm"][..., 1]
    if rough is not None:
        if float(rough.std()) < 0.01:
            add("warn", "roughness", f"standard deviation {rough.std():.4f}: a flat roughness map reads as CG; "
                "add handling marks or use a factor and save the texture")
        if float(rough.mean()) < 0.05:
            add("warn", "roughness", f"mean {rough.mean():.3f} is near a perfect mirror; is this a gloss map?")
    if "gloss" in data:
        add("warn", "gloss", "gloss map found: invert it for metallic-roughness (load_texture_set.py does)")

    if "normal" in data and data["normal"].shape[-1] < 3:
        add("error", "normal", "single-channel image; this is a height map or a wrong export")
    elif "normal" in data:
        n = data["normal"][..., :3] * 2 - 1
        length = np.linalg.norm(n, axis=-1)
        if float(n[..., 2].mean()) < 0.5:
            add("error", "normal", "blue channel is not dominant; this is not a tangent-space normal map")
        elif float(np.mean(np.abs(length - 1) > 0.1)) > 0.05:
            add("warn", "normal", "many vectors are not unit length (sRGB-converted or blurred without renormalising)")
        convention = maps["normal"]["convention"]
        height = data.get("height")
        if height is not None and height.shape[:2] == n.shape[:2]:
            # Rows run downwards: for OpenGL (+Y up) green rises with height as the row index rises.
            slope = np.gradient(height[..., 0], axis=0)
            if slope.std() > 1e-6 and n[..., 1].std() > 1e-6:
                corr = float(np.corrcoef(slope.ravel(), n[..., 1].ravel())[0, 1])
                if abs(corr) > 0.3:
                    detected = "OPENGL" if corr > 0 else "DIRECTX"
                    if convention and detected != convention:
                        add("error", "normal", f"named {convention} but agrees with the height map as {detected}")
                    else:
                        add("info", "normal", f"matches the height map as {detected}")
        elif convention is None:
            add("info", "normal", "convention not in the file name and no height map to test against")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0], epilog=__doc__.split("\n", 2)[2],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="warnings fail too")
    args = parser.parse_args(argv)
    try:
        findings = check_set(args.folder)
    except (OSError, ValueError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    errors = sum(f["level"] == "error" for f in findings)
    warnings = sum(f["level"] == "warn" for f in findings)
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "findings": findings}, indent=2))
    else:
        for f in findings:
            print(f"{f['level']:5}  {f['map']}: {f['message']}")
        print(f"{errors} error(s), {warnings} warning(s)")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())

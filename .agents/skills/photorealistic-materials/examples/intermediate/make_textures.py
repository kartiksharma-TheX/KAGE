#!/usr/bin/env python3
"""Make a small test texture set: a painted steel plate with worn edges. Needs numpy and Pillow.

    python make_textures.py --out out/panel            a clean set
    python make_textures.py --out out/bad --broken     the same set with three common export mistakes

This is test data for the loader and checker, not a lesson in texture generation
(see the procedural-texture-generation skill for that).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def value_noise(np, rng, size, cells):
    grid = rng.random((cells + 1, cells + 1))
    t = np.linspace(0, cells, size, endpoint=False)
    i = t.astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    top = grid[i][:, i] * (1 - f) + grid[i][:, i + 1] * f
    bottom = grid[i + 1][:, i] * (1 - f) + grid[i + 1][:, i + 1] * f
    return top * (1 - f[:, None]) + bottom * f[:, None]


def make(out: Path, size: int = 512, broken: bool = False, seed: int = 11) -> list[str]:
    import numpy as np
    from PIL import Image

    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size] / size
    edge = np.minimum.reduce([x, 1 - x, y, 1 - y])
    breakup = value_noise(np, rng, size, 40) * 0.6 + value_noise(np, rng, size, 160) * 0.4
    worn = np.clip((0.06 - edge + (breakup - 0.5) * 0.09) * 60, 0, 1)          # 1 = bare metal
    smudge = np.clip((value_noise(np, rng, size, 6) - 0.45) * 2.5, 0, 1)
    fine = value_noise(np, rng, size, 256)

    paint = np.array([0.03, 0.17, 0.19]) * (0.93 + 0.14 * value_noise(np, rng, size, 12))[..., None]
    steel = np.array([0.66, 0.63, 0.59]) * (0.92 + 0.16 * fine)[..., None]
    if broken:
        paint = paint * 0.08                                                    # near-black albedo
    base_linear = np.clip(paint * (1 - worn[..., None]) + steel * worn[..., None], 0, 1)
    base = np.where(base_linear <= 0.0031308, base_linear * 12.92, 1.055 * base_linear ** (1 / 2.4) - 0.055)

    rough = np.clip((0.34 + 0.16 * smudge + 0.05 * (fine - 0.5)) * (1 - worn) + (0.26 + 0.2 * fine) * worn, 0, 1)
    metallic = np.full_like(worn, 0.5) if broken else worn
    # Paint is a layer on top of the metal, so it stands higher than the bare patches.
    height = np.clip(0.5 + 0.35 * (1 - worn) + 0.02 * (fine - 0.5), 0, 1)
    strength = 2.5
    d_row, d_col = np.gradient(height)
    normal = np.stack([-d_col * strength, d_row * strength, np.ones_like(height)], -1)   # OpenGL, +Y up
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    if broken:
        normal[..., 1] *= -1                                                    # DirectX data, GL file name

    out.mkdir(parents=True, exist_ok=True)

    def save(name, array):
        data = np.round(np.clip(array, 0, 1) * 255).astype(np.uint8)
        Image.fromarray(data).save(out / name, optimize=True)
        return name

    return [
        save("panel_BaseColor.png", base),
        save("panel_Roughness.png", rough),
        save("panel_Metallic.png", metallic),
        save("panel_Height.png", height),
        save("panel_Normal_GL.png", normal * 0.5 + 0.5),
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=Path("out/panel"))
    parser.add_argument("--size", type=int, default=512, choices=(128, 256, 512, 1024))
    parser.add_argument("--broken", action="store_true", help="write the faulty variant")
    args = parser.parse_args(argv)
    try:
        names = make(args.out, args.size, args.broken)
    except ImportError as missing:
        print(f"error: {missing.name} is required: python -m pip install numpy pillow", file=sys.stderr)
        return 2
    print(f"wrote {len(names)} maps to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

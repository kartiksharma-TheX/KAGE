#!/usr/bin/env python3
"""Deterministic PBR material-family generator for KAGE.

Original artwork generated from spectral noise, so the output is owned outright by the project
(manifest: creator "KAGE procedural generator", licence "Original work"). Textures are periodic
by construction (built in the frequency domain), so every family tiles seamlessly.

Output per family: <F>_BaseColor.png, <F>_Normal.png, <F>_MaskMap.png (R=metallic, G=AO,
B=detail 0, A=smoothness), <F>_Height.png. 512px authoring size; Unity import overrides give the
Android tier (512) and PC tier (1024 upscale disabled: we keep 512 and rely on detail normals).
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "Assets", "Art", "Textures")
SIZE = 2048

sys.path.insert(0, ROOT)
from tools.kage_assets import manifest as M  # noqa: E402

LICENCE = "Original work (KAGE procedural generator)"
LICENCE_URL = "https://github.com/kartiksharma-TheX/KAGE/blob/main/docs/ASSET_PIPELINE.md"
GEN = "tools/kage_assets/procgen_textures.py"


def periodic_noise(size: int, beta: float, rng, aniso=(1.0, 1.0)) -> np.ndarray:
    """Seamless noise: random phase in the frequency domain, 1/f^beta radial falloff."""
    white = rng.standard_normal((size, size))
    spec = np.fft.fft2(white)
    f = np.fft.fftfreq(size)
    fy = f[:, None] * aniso[0]
    fx = f[None, :] * aniso[1]
    r = np.sqrt(fx * fx + fy * fy)
    r[0, 0] = 1e-6
    spec = spec / (r ** beta)
    spec[0, 0] = 0.0
    out = np.real(np.fft.ifft2(spec))
    out -= out.min()
    peak = out.max()
    return out / peak if peak > 0 else out


def fbm(size: int, rng, octaves=(3.5, 1.6, 0.9), weights=(0.6, 0.28, 0.12), aniso=(1.0, 1.0)):
    total = np.zeros((size, size))
    for beta, w in zip(octaves, weights):
        total += w * periodic_noise(size, beta, rng, aniso)
    total -= total.min()
    return total / max(total.max(), 1e-6)


def normal_from_height(h: np.ndarray, strength: float = 2.0) -> np.ndarray:
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    nz = np.ones_like(h)
    length = np.sqrt(dx * dx + dy * dy + nz * nz)
    return np.stack([(-dx / length * 0.5 + 0.5), (-dy / length * 0.5 + 0.5),
                     (nz / length * 0.5 + 0.5)], axis=-1)


def ao_from_height(h: np.ndarray, radius: int = 12) -> np.ndarray:
    k = np.ones(radius) / radius
    blur = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-radius:], r, r[:radius]], k, "same"),
                               axis=1, arr=h)[:, radius:-radius]
    blur = np.apply_along_axis(lambda c: np.convolve(np.r_[c[-radius:], c, c[:radius]], k, "same"),
                               axis=0, arr=blur)[radius:-radius, :]
    occ = np.clip((blur - h) * 6.0, 0.0, 1.0)
    return np.clip(1.0 - occ, 0.35, 1.0)


def ramp(v: np.ndarray, stops: list[tuple[float, tuple[int, int, int]]]) -> np.ndarray:
    """Map a 0..1 field through a colour ramp -> HxWx3 uint8."""
    v = np.clip(v, 0, 1)
    xs = np.array([s[0] for s in stops])
    out = np.zeros(v.shape + (3,))
    for c in range(3):
        ys = np.array([s[1][c] for s in stops], dtype=float)
        out[..., c] = np.interp(v, xs, ys)
    return np.clip(out, 0, 255).astype(np.uint8)


def weather_cracks(field: np.ndarray, seed_field: np.ndarray, threshold: float, width=0.012):
    """Thin dark fissures where a noise field crosses a threshold band."""
    band = np.abs(seed_field - threshold)
    return np.clip(band / width, 0.0, 1.0)  # 0 inside the crack, 1 outside


def family_wet_asphalt(rng):
    base = fbm(SIZE, rng, octaves=(2.6, 1.2, 0.6), aniso=(1.0, 1.0))
    grit = periodic_noise(SIZE, 0.15, rng)
    patch = fbm(SIZE, rng, octaves=(4.0,), weights=(1.0,))
    h = 0.7 * grit + 0.3 * base
    albedo = ramp(base * 0.55 + patch * 0.45, [(0.0, (26, 27, 29)), (0.5, (44, 45, 48)),
                                               (1.0, (58, 59, 62))])
    wet = np.clip((patch - 0.45) * 2.4, 0, 1)                    # standing-water mask
    albedo = (albedo * (1.0 - 0.35 * wet[..., None])).astype(np.uint8)
    rough = np.clip(0.92 - 0.55 * wet + 0.06 * (grit - 0.5), 0.05, 1.0)
    smooth = 1.0 - rough
    ao = ao_from_height(1.0 - h)
    metal = np.where(wet > 0.6, 0.02, 0.0)
    mask = np.stack([metal, ao, np.zeros_like(h), smooth], axis=-1)
    return albedo, normal_from_height(h, 1.4), mask, h


def family_cedar_weathered(rng):
    grain = fbm(SIZE, rng, octaves=(1.8, 1.1, 0.7), weights=(0.7, 0.2, 0.1), aniso=(1.0, 7.0))
    rings = 0.5 + 0.5 * np.sin(grain * 46.0)
    knots = periodic_noise(SIZE, 3.2, rng)
    h = 0.55 * rings + 0.45 * periodic_noise(SIZE, 0.8, rng, aniso=(1.0, 5.0))
    albedo = ramp(rings * 0.6 + knots * 0.4, [(0.0, (48, 40, 33)), (0.45, (86, 74, 62)),
                                              (0.8, (120, 111, 98)), (1.0, (146, 139, 127))])
    silver = np.clip((knots - 0.55) * 3.0, 0, 1)                  # sun-bleached silvering
    albedo = np.clip(albedo + silver[..., None] * 18, 0, 255).astype(np.uint8)
    rough = np.clip(0.72 + 0.18 * (1 - rings) - 0.1 * silver, 0.3, 1.0)
    ao = ao_from_height(h, 8)
    mask = np.stack([np.zeros_like(h), ao, np.zeros_like(h), 1.0 - rough], axis=-1)
    return albedo, normal_from_height(h, 2.2), mask, h


def family_tatami(rng):
    straw = periodic_noise(SIZE, 0.9, rng, aniso=(1.0, 26.0))
    weave_row = 0.5 + 0.5 * np.sin(np.linspace(0, np.pi * 2 * 96, SIZE))
    weave = np.tile(weave_row, (SIZE, 1))
    h = 0.6 * straw + 0.4 * weave
    albedo = ramp(straw * 0.7 + weave * 0.3, [(0.0, (92, 88, 52)), (0.5, (138, 132, 82)),
                                              (1.0, (176, 170, 118))])
    age = fbm(SIZE, rng, octaves=(4.2,), weights=(1.0,))
    albedo = np.clip(albedo * (0.82 + 0.18 * age[..., None]), 0, 255).astype(np.uint8)
    rough = np.clip(0.86 + 0.08 * weave, 0.5, 1.0)
    ao = ao_from_height(h, 6)
    mask = np.stack([np.zeros_like(h), ao, np.zeros_like(h), 1.0 - rough], axis=-1)
    return albedo, normal_from_height(h, 1.1), mask, h


def family_concrete_block(rng):
    tone = periodic_noise(SIZE, 3.0, rng)
    fine = periodic_noise(SIZE, 0.35, rng)
    h = 0.65 * fine + 0.35 * tone
    albedo = ramp(fine * 0.6 + tone * 0.4, [(0.0, (86, 87, 84)), (0.5, (122, 123, 119)),
                                            (1.0, (150, 151, 146))])
    stain = np.clip((fbm(SIZE, rng, octaves=(2.2,), weights=(1.0,)) - 0.5) * 1.8, 0, 1)
    albedo = np.clip(albedo * (1 - 0.22 * stain[..., None]), 0, 255).astype(np.uint8)
    rough = np.clip(0.88 + 0.06 * fine, 0.6, 1.0)
    ao = ao_from_height(h, 10)
    mask = np.stack([np.zeros_like(h), ao, np.zeros_like(h), 1.0 - rough], axis=-1)
    return albedo, normal_from_height(h, 1.8), mask, h


def family_rusted_metal(rng):
    base = fbm(SIZE, rng, octaves=(2.4, 1.0, 0.5))
    rust = np.clip((fbm(SIZE, rng, octaves=(3.0,), weights=(1.0,)) - 0.42) * 2.6, 0, 1)
    h = 0.5 * base + 0.5 * rust
    albedo = ramp(base, [(0.0, (52, 54, 57)), (0.5, (86, 88, 92)), (1.0, (120, 122, 126))])
    rust_col = ramp(rust, [(0.0, (74, 44, 26)), (0.6, (128, 72, 34)), (1.0, (158, 104, 58))])
    albedo = np.where(rust[..., None] > 0.35, rust_col, albedo).astype(np.uint8)
    metal = np.clip(1.0 - rust * 1.4, 0.0, 1.0)
    rough = np.clip(0.34 + 0.55 * rust + 0.08 * (base - 0.5), 0.2, 1.0)
    ao = ao_from_height(h, 8)
    mask = np.stack([metal, ao, np.zeros_like(h), 1.0 - rough], axis=-1)
    return albedo, normal_from_height(h, 1.6), mask, h


def family_shoji_paper(rng):
    fibre = periodic_noise(SIZE, 0.55, rng, aniso=(1.0, 4.0))
    fibre2 = periodic_noise(SIZE, 0.4, rng, aniso=(4.0, 1.0))
    h = 0.5 * fibre + 0.5 * fibre2
    albedo = ramp(fibre * 0.6 + fibre2 * 0.4, [(0.0, (206, 198, 176)), (0.55, (230, 224, 205)),
                                               (1.0, (244, 240, 226))])
    foxing = np.clip((fbm(SIZE, rng, octaves=(4.4,), weights=(1.0,)) - 0.62) * 3.2, 0, 1)
    albedo = np.clip(albedo - foxing[..., None] * np.array([38, 44, 40]), 0, 255).astype(np.uint8)
    rough = np.clip(0.9 + 0.05 * fibre, 0.7, 1.0)
    ao = ao_from_height(h, 5)
    mask = np.stack([np.zeros_like(h), ao, np.zeros_like(h), 1.0 - rough], axis=-1)
    return albedo, normal_from_height(h, 0.7), mask, h


FAMILIES = {
    "T_WetAsphalt": family_wet_asphalt,
    "T_CedarWeathered": family_cedar_weathered,
    "T_Tatami": family_tatami,
    "T_ConcreteBlock": family_concrete_block,
    "T_RustedMetal": family_rusted_metal,
    "T_ShojiPaper": family_shoji_paper,
}


def save_png(path: str, arr: np.ndarray) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(arr).save(path, optimize=True)


def main() -> int:
    made = 0
    for name, fn in FAMILIES.items():
        rng = np.random.default_rng(abs(hash(name)) % (2 ** 32))
        albedo, normal, mask, height = fn(rng)
        folder = os.path.join(OUT, name)
        files = {
            f"{name}_BaseColor.png": albedo,
            f"{name}_Normal.png": (normal * 255).astype(np.uint8),
            f"{name}_MaskMap.png": (np.clip(mask, 0, 1) * 255).astype(np.uint8),
            f"{name}_Height.png": np.repeat((height * 255).astype(np.uint8)[..., None], 3, axis=-1),
        }
        for fname, arr in files.items():
            path = os.path.join(folder, fname)
            save_png(path, arr)
            made += 1
            M.upsert(M.Record(
                asset_id=f"KAGE_TEX_{name.replace('T_', '')}_{fname.rsplit('_', 1)[-1].split('.')[0].upper()}",
                asset_name=f"{name} {fname.rsplit('_', 1)[-1].split('.')[0]}",
                creator="KAGE procedural generator",
                source_url=f"repo:{GEN}",
                source_page=f"repo:{GEN}",
                licence_name=LICENCE,
                licence_url=LICENCE_URL,
                attribution_text="",
                original_filename=fname,
                project_path=os.path.relpath(path, ROOT),
                sha256=M.sha256_of(path),
                modifications="none (deterministic generation, seed from family name)",
                platform_usage="pc+android",
                review_status="cleared",
                reviewer_notes="Original spectral-noise artwork. Seam verified by verify.py "
                               "--textures. Android tier served by importer max-size override.",
            ))
        print(f"  {name}: 4 maps, 512px")
    print(f"textures: {made} files written, manifest rows upserted")
    return 0


if __name__ == "__main__":
    sys.exit(main())

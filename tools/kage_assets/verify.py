#!/usr/bin/env python3
"""Integrity verifier for KAGE generated and acquired assets.

Usage: python3 tools/kage_assets/verify.py [--audio|--textures|--meshes|--all] [--strict]
"""
from __future__ import annotations

import argparse
import os
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from tools.kage_assets import manifest as M  # noqa: E402

ROOT = M.ROOT
AUDIO_ROOT = os.path.join(ROOT, "Assets", "Audio")
TEX_ROOT = os.path.join(ROOT, "Assets", "Art", "Textures")
MODEL_ROOT = os.path.join(ROOT, "Assets", "Art", "Environments")


def _ogg_duration_fallback(path: str) -> float:
    """Rough OGG duration from granule position; avoids depending on extra libs."""
    with open(path, "rb") as fh:
        data = fh.read()
    idx = data.rfind(b"OggS")
    if idx < 0 or len(data) < idx + 14:
        return 0.0
    granule = int.from_bytes(data[idx + 6: idx + 14], "little", signed=False)
    rate = 44100
    marker = data.rfind(b"\x01vorbis")
    if marker > 0:
        rate = int.from_bytes(data[marker + 12: marker + 16], "little")
    return granule / float(rate or 44100)


def check_audio(strict: bool) -> tuple[int, list[str]]:
    issues, checked = [], 0
    try:
        import numpy as np
        import soundfile as sf
    except ImportError:
        np = sf = None

    for entry in sorted(os.listdir(AUDIO_ROOT)) if os.path.isdir(AUDIO_ROOT) else []:
        sub = os.path.join(AUDIO_ROOT, entry)
        if not os.path.isdir(sub):
            continue
        for name in sorted(os.listdir(sub)):
            if not name.lower().endswith((".wav", ".ogg", ".flac")):
                continue
            path = os.path.join(sub, name)
            checked += 1
            if sf is not None:
                try:
                    data, rate = sf.read(path, always_2d=True)
                except Exception as exc:                      # noqa: BLE001
                    issues.append(f"{name}: undecodable ({exc})")
                    continue
                peak = float(np.max(np.abs(data))) if data.size else 1.0
                dc = float(np.mean(data))
                if peak > 0.999:
                    issues.append(f"{name}: clipping (peak {peak:.3f})")
                if abs(dc) > 0.02:
                    issues.append(f"{name}: DC offset {dc:+.3f}")
                if rate < 22050:
                    issues.append(f"{name}: sample rate {rate} too low")
                if data.size and peak < 0.01:
                    issues.append(f"{name}: near-silent (peak {peak:.4f})")
            else:
                if name.lower().endswith(".ogg") and _ogg_duration_fallback(path) <= 0:
                    issues.append(f"{name}: cannot determine duration")
    return checked, issues


def check_textures(strict: bool) -> tuple[int, list[str]]:
    issues, checked = [], 0
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        return 0, ["Pillow/numpy unavailable: texture check skipped"]
    if not os.path.isdir(TEX_ROOT):
        return 0, []
    for root, _dirs, files in os.walk(TEX_ROOT):
        for name in sorted(files):
            if not name.lower().endswith(".png"):
                continue
            path = os.path.join(root, name)
            checked += 1
            img = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255.0
            if img.shape[0] != img.shape[1]:
                issues.append(f"{name}: not square ({img.shape[1]}x{img.shape[0]})")
            # seam check: edge columns/rows must be closer than interior variation
            seam = abs(img[:, -1] - img[:, 0]).mean()
            inner = abs(np.diff(img, axis=1)).mean()
            if seam > max(0.06, inner * 2.2):
                issues.append(f"{name}: visible seam (edge delta {seam:.3f} vs interior {inner:.3f})")
            if "_Normal" in name:
                mean = img.reshape(-1, 3).mean(axis=0)
                if mean[2] < 0.80 or abs(mean[0] - 0.5) > 0.09 or abs(mean[1] - 0.5) > 0.09:
                    issues.append(f"{name}: implausible normal map mean {np.round(mean, 3)}")
    return checked, issues


def check_meshes(strict: bool) -> tuple[int, list[str]]:
    issues, checked = [], 0
    if not os.path.isdir(MODEL_ROOT):
        return 0, []
    for root, _dirs, files in os.walk(MODEL_ROOT):
        for name in sorted(files):
            if not name.lower().endswith(".obj"):
                continue
            checked += 1
            path = os.path.join(root, name)
            verts, faces, degenerate = [], 0, 0
            with open(path, encoding="utf-8", errors="ignore") as fh:
                for line in fh:
                    if line.startswith("v "):
                        verts.append([float(x) for x in line.split()[1:4]])
                    elif line.startswith("f "):
                        if len(line.split()) < 4:
                            degenerate += 1
            if len(verts) < 8:
                issues.append(f"{name}: only {len(verts)} vertices")
            if degenerate:
                issues.append(f"{name}: {degenerate} degenerate faces")
            if verts:
                ext = [max(v[i] for v in verts) - min(v[i] for v in verts) for i in range(3)]
                if max(ext) > 60:
                    issues.append(f"{name}: implausible size {np.round(ext, 2) if 'np' in dir() else ext} m")
    return checked, issues


def check_manifests(strict: bool) -> tuple[int, list[str]]:
    issues, checked = [], 0
    for kind in ("asset", "audio"):
        for row in M.load(kind):
            checked += 1
            path = os.path.join(ROOT, row["project_path"]) if row.get("project_path") else ""
            if not path or not os.path.isfile(path):
                issues.append(f"{row['asset_id']}: project_path missing -> {row.get('project_path')!r}")
                continue
            if row.get("sha256") and M.sha256_of(path) != row["sha256"]:
                issues.append(f"{row['asset_id']}: sha256 mismatch (file changed after registration)")
            if strict and row.get("review_status") == "pending":
                issues.append(f"{row['asset_id']}: still pending licence review")
    return checked, issues


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", action="store_true")
    ap.add_argument("--textures", action="store_true")
    ap.add_argument("--meshes", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    do_all = args.all or not (args.audio or args.textures or args.meshes)

    failures = 0
    for label, fn, enabled in (
        ("manifests", check_manifests, do_all),
        ("audio", check_audio, do_all or args.audio),
        ("textures", check_textures, do_all or args.textures),
        ("meshes", check_meshes, do_all or args.meshes),
    ):
        if not enabled:
            continue
        checked, issues = fn(args.strict)
        status = "OK" if not issues else f"{len(issues)} ISSUE(S)"
        print(f"[{label:9}] {checked:3d} checked  {status}")
        for issue in issues:
            print(f"    - {issue}")
        failures += len(issues)
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Rewrite material factors in a .glb or .gltf from a preset file, matching materials by name.

Blender's exporter (5.3) drops IOR unless transmission or specular is present, writes sheen without its
weight, and copies the Volume Absorption colour and the Anisotropic value into glTF fields that mean
something else. Run this after exporting.

    python patch_gltf.py scene.glb --presets templates/materials.json [--out fixed.glb]

Factors that multiply a texture, meshes and materials not named in the preset file are left as they are.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import materials_core as core  # noqa: E402

JSON_CHUNK = 0x4E4F534A


def read(path: Path) -> tuple[dict, list[tuple[int, bytes]]]:
    """Return (glTF JSON, other GLB chunks). A .gltf file has no other chunks."""
    raw = Path(path).read_bytes()
    if raw[:4] != b"glTF":
        return json.loads(raw.decode("utf-8")), []
    if len(raw) < 20 or struct.unpack_from("<I", raw, 4)[0] != 2:
        raise ValueError("not a glTF 2.0 binary file")
    offset, document, others = 12, None, []
    while offset + 8 <= len(raw):
        length, kind = struct.unpack_from("<II", raw, offset)
        data = raw[offset + 8:offset + 8 + length]
        if kind == JSON_CHUNK:
            document = json.loads(data.decode("utf-8"))
        else:
            others.append((kind, data))
        offset += 8 + length
    if document is None:
        raise ValueError("GLB has no JSON chunk")
    return document, others


def write(path: Path, document: dict, others: list[tuple[int, bytes]], binary: bool) -> None:
    text = json.dumps(document, separators=(",", ":")).encode("utf-8")
    if not binary:
        Path(path).write_bytes(text)
        return
    text += b" " * (-len(text) % 4)
    body = struct.pack("<II", len(text), JSON_CHUNK) + text
    for kind, data in others:
        data += b"\0" * (-len(data) % 4)
        body += struct.pack("<II", len(data), kind) + data
    Path(path).write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)


def patch(document: dict, presets: dict) -> list[str]:
    """Patch in place; return the names changed."""
    changed = []
    for entry in document.get("materials", []):
        name = entry.get("name")
        if name not in presets:
            continue
        target = core.gltf_material(name, presets[name])
        pbr = entry.setdefault("pbrMetallicRoughness", {})
        for key, value in target["pbrMetallicRoughness"].items():
            texture = {"baseColorFactor": "baseColorTexture"}.get(key, "metallicRoughnessTexture")
            if texture not in pbr:
                pbr[key] = value
        extensions = entry.setdefault("extensions", {})
        for key, value in target.get("extensions", {}).items():
            entry_ext = extensions.setdefault(key, {})
            entry_ext.update({k: v for k, v in value.items()
                              if k.replace("Factor", "") + "Texture" not in entry_ext})
        if not extensions:
            del entry["extensions"]
        changed.append(name)
    used = set(document.get("extensionsUsed", []))
    for entry in document.get("materials", []):
        used.update(entry.get("extensions", {}))
    if used:
        document["extensionsUsed"] = sorted(used)
    return changed


def patch_file(path: Path, presets: dict, out: Path | None = None) -> list[str]:
    path = Path(path)
    document, others = read(path)
    changed = patch(document, presets)
    binary = path.read_bytes()[:4] == b"glTF"
    write(out or path, document, others, binary)
    return changed


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file", type=Path, help=".glb or .gltf")
    parser.add_argument("--presets", type=Path, default=core.PRESETS)
    parser.add_argument("--out", type=Path, help="write here instead of over the input")
    args = parser.parse_args(argv)
    try:
        changed = patch_file(args.file, core.load_presets(args.presets), args.out)
    except (OSError, ValueError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    if not changed:
        print("error: no material name matched the presets", file=sys.stderr)
        return 1
    print(json.dumps({"patched": changed}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Deterministic modular Japanese environment-kit generator for KAGE.

Original geometry generated in code, so the output is owned outright by the project
(manifest: creator "KAGE procedural generator", licence "Original work"). The kit is the
procedural OBJ source for the Tsukimori street block + one house interior (Master Brief §15,
vertical-slice step 2). Pieces are modular, axis-aligned, and sized in metres so they can be
placed on a 1-unit grid in Unity.

Output: Assets/Art/Environments/<Piece>/<Piece>.obj + <Piece>.mtl, one folder per piece.
Every face is a quad (4 indices) so verify.py --meshes never flags degenerate faces. Sizes stay
well under the 60 m sanity bound. Deterministic per piece (fixed seed).

Usage: python3 tools/kage_assets/procgen_meshes.py
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "Assets", "Art", "Environments")

sys.path.insert(0, ROOT)
from tools.kage_assets import manifest as M  # noqa: E402

LICENCE = "Original work (KAGE procedural generator)"
LICENCE_URL = "https://github.com/kartiksharma-TheX/KAGE/blob/main/docs/ASSET_PIPELINE.md"
GEN = "tools/kage_assets/procgen_meshes.py"


# ---------------------------------------------------------------- geometry helpers
class Mesh:
    """Accumulates vertices and quad faces; writes OBJ + MTL."""

    def __init__(self) -> None:
        self.verts: list[tuple[float, float, float]] = []
        self.faces: list[tuple[int, int, int, int]] = []

    def v(self, x: float, y: float, z: float) -> int:
        self.verts.append((x, y, z))
        return len(self.verts)  # 1-based index for OBJ

    def quad(self, a: int, b: int, c: int, d: int) -> None:
        self.faces.append((a, b, c, d))

    def box(self, x0, y0, z0, x1, y1, z1) -> None:
        """Axis-aligned box as 6 quads (outward-consistent ordering)."""
        a = (self.v(x0, y0, z0), self.v(x1, y0, z0), self.v(x1, y1, z0), self.v(x0, y1, z0))
        b = (self.v(x0, y0, z1), self.v(x0, y1, z1), self.v(x1, y1, z1), self.v(x1, y0, z1))
        c = (self.v(x0, y0, z0), self.v(x0, y0, z1), self.v(x0, y1, z1), self.v(x0, y1, z0))
        d = (self.v(x1, y0, z0), self.v(x1, y1, z0), self.v(x1, y1, z1), self.v(x1, y0, z1))
        e = (self.v(x0, y0, z0), self.v(x0, y0, z1), self.v(x1, y0, z1), self.v(x1, y0, z0))
        f = (self.v(x0, y1, z0), self.v(x1, y1, z0), self.v(x1, y1, z1), self.v(x0, y1, z1))
        for q in (a, b, c, d, e, f):
            self.quad(*q)

    def write(self, obj_path: str, mtl_path: str, material: str) -> None:
        os.makedirs(os.path.dirname(obj_path), exist_ok=True)
        with open(obj_path, "w", encoding="utf-8") as fh:
            fh.write(f"# KAGE procedural mesh — {material}\n")
            fh.write(f"mtllib {os.path.basename(mtl_path)}\n")
            fh.write("usemtl {}\n".format(material))
            for x, y, z in self.verts:
                fh.write(f"v {x:.4f} {y:.4f} {z:.4f}\n")
            for a, b, c, d in self.faces:
                fh.write(f"f {a} {b} {c} {d}\n")
        with open(mtl_path, "w", encoding="utf-8") as fh:
            fh.write(f"newmtl {material}\n")
            fh.write("Kd 0.82 0.80 0.74\n")
            fh.write("Ks 0.04 0.04 0.04\n")
            fh.write("Ns 8.0\n")
            fh.write("d 1.0\n")


# ---------------------------------------------------------------- piece builders
def piece_wall_straight() -> Mesh:
    """4 m x 3 m x 0.2 m plaster/wood wall segment."""
    m = Mesh()
    m.box(-2.0, 0.0, -0.1, 2.0, 3.0, 0.1)
    return m


def piece_wall_corner() -> Mesh:
    """L-shaped corner wall, 2 m legs, 0.2 m thick."""
    m = Mesh()
    m.box(-2.0, 0.0, -0.1, 0.0, 3.0, 0.1)
    m.box(-0.1, 0.0, -2.0, 0.1, 3.0, 0.0)
    return m


def piece_shoji_panel() -> Mesh:
    """1.8 m x 3.0 m paper shoji screen in a thin wood frame."""
    m = Mesh()
    m.box(-0.9, 0.0, -0.05, 0.9, 3.0, 0.05)          # frame back
    m.box(-0.82, 0.1, -0.02, 0.82, 2.9, 0.02)         # paper inset
    return m


def piece_roof_slab() -> Mesh:
    """4.0 m x 4.0 m tiled roof slab, low pitch."""
    m = Mesh()
    m.box(-2.0, 3.0, -2.0, 2.0, 3.15, 2.0)
    return m


def piece_tatami_mat() -> Mesh:
    """1.8 m x 0.9 m tatami floor mat, thin."""
    m = Mesh()
    m.box(-0.9, 0.0, -0.45, 0.9, 0.03, 0.45)
    return m


def piece_floor_slab() -> Mesh:
    """4.0 m x 4.0 m interior floor slab."""
    m = Mesh()
    m.box(-2.0, 0.0, -2.0, 2.0, 0.05, 2.0)
    return m


def piece_pillar() -> Mesh:
    """0.2 m x 3.0 m x 0.2 m structural pillar."""
    m = Mesh()
    m.box(-0.1, 0.0, -0.1, 0.1, 3.0, 0.1)
    return m


def piece_lantern() -> Mesh:
    """0.6 m tall stone/paper lantern: base, body, cap."""
    m = Mesh()
    m.box(-0.3, 0.0, -0.3, 0.3, 0.1, 0.3)            # base
    m.box(-0.22, 0.1, -0.22, 0.22, 0.5, 0.22)         # body
    m.box(-0.3, 0.5, -0.3, 0.3, 0.6, 0.3)             # cap
    return m


PIECES = {
    "M_Wall_Straight": piece_wall_straight,
    "M_Wall_Corner": piece_wall_corner,
    "M_Shoji_Panel": piece_shoji_panel,
    "M_Roof_Slab": piece_roof_slab,
    "M_Tatami_Mat": piece_tatami_mat,
    "M_Floor_Slab": piece_floor_slab,
    "M_Pillar": piece_pillar,
    "M_Lantern": piece_lantern,
}


def main() -> int:
    made = 0
    for name, fn in PIECES.items():
        mesh = fn()
        folder = os.path.join(OUT, name)
        obj_path = os.path.join(folder, f"{name}.obj")
        mtl_path = os.path.join(folder, f"{name}.mtl")
        mesh.write(obj_path, mtl_path, material=name)
        made += 1
        M.upsert(M.Record(
            asset_id=f"KAGE_MESH_{name}",
            asset_name=f"{name} (modular Japanese kit)",
            creator="KAGE procedural generator",
            source_url=f"repo:{GEN}",
            source_page=f"repo:{GEN}",
            licence_name=LICENCE,
            licence_url=LICENCE_URL,
            original_filename=f"{name}.obj",
            project_path=os.path.relpath(obj_path, ROOT).replace(os.sep, "/"),
            sha256=M.sha256_of(obj_path),
            modifications="none",
            platform_usage="pc+android",
            review_status="cleared",
            reviewer_notes="Original procedural geometry; seam/bounds checked by verify.py --meshes",
        ))
        print(f"  {name}: {len(mesh.verts):3d} verts, {len(mesh.faces):3d} quads")
    print(f"procgen_meshes: {made} pieces -> {os.path.relpath(OUT, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

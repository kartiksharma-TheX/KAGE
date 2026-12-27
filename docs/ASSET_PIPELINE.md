# Asset acquisition and generation pipeline

Two paths, one gate. Nothing reaches `Assets/` without a manifest row (see
`.agents/skills/kage-asset-license-auditor/SKILL.md`).

## A. Acquisition (`tools/kage_assets/fetch.py`)

Curated picks → licence check → download → payload screening → media decode proof → SHA-256 →
manifest row. Forbidden extensions and `MZ`/`ELF` headers are refused outright; files over 40 MB
are refused; every file must decode as real media before it is registered.

Supported transport today: GitHub blob API (`api.github.com`), the only approved-source transport
reachable from the sandbox. Source registry: `tools/kage_assets/sources/*.json`.

```bash
.venv/bin/python tools/kage_assets/fetch.py --check
.venv/bin/python tools/kage_assets/fetch.py --picks tools/kage_assets/sources/github_cc0_audio.json
```

`review_status` semantics: `cleared` (licence verified at item level), `cleared-attribution`
(attribution text required and surfaced in credits), `pending` (repo-level claim unverified —
human review required before commercial release), `rejected`.

### Verified source in use
| Field | Value |
|---|---|
| Repository | `lavenderdotpet/CC0-Public-Domain-Sounds` |
| Licence claim | CC0 1.0 Universal (`LICENSE` in repo, SPDX `CC0-1.0`) |
| Commit pinned at fetch | recorded per row in the manifest `reviewer_notes` |
| Items taken | 5 `cleared`, 5 `pending` (aggregator packs whose upstream authors are unverified) |

## B. Generation (original work, owned by the project)

| Generator | Output | Verified by |
|---|---|---|
| `procgen_textures.py` | 6 PBR families × 4 maps, 512 px, spectral-noise tileable | `verify.py --textures` seam/normal-map checks |
| `procgen_audio.py` | 19 cues: 8 beds, 2 music, 9 SFX/footsteps, OGG q4 / WAV16 | `verify.py --audio` clipping/DC/silence checks |
| `procgen_meshes.py` (next phase) | modular Japanese kit as OBJ + MTL | `verify.py --meshes` bounds/degenerate-face checks |

Generated assets are registered with `licence_name = "Original work (KAGE procedural …)"` and the
generator path as source, so provenance is reproducible from a single command with fixed seeds.

## C. Integrity gate

```bash
.venv/bin/python tools/kage_assets/verify.py --all          # dev
.venv/bin/python tools/kage_assets/verify.py --all --strict # release: fails on pending rows
```

Checks: manifest ↔ file existence, SHA-256 drift, audio clipping/DC/near-silence/sample rate,
texture squareness + seam delta + normal-map plausibility, mesh vertex count and degenerate faces.

## D. Platform tiers

Authoring size is 512 px textures and 44.1 kHz audio. PC uses them at full size with detail
normals; Android tiers are produced by Unity importer overrides (max size 512, ASTC 6×6, OGG q2),
not by committing duplicate files. See `kage-pbr-material-pipeline` and
`kage-android-performance`.

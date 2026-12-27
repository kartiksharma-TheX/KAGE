---
name: kage-android-performance
description: >
  KAGE Android ARM64 rules: quality presets, texture/audio compression, resolution scaling,
  memory budget, thermal behaviour, Addressables groups and the device-test protocol. Use for
  any Android build, preset or asset-delivery change. Not for PC presets (`kage-pc-release`).
---

# KAGE Android performance

## Presets (data-driven, applied at boot)
| Preset | Render scale | Shadows | Textures | Fog/rain | Target |
|---|---|---|---|---|---|
| Low | 0.75, upscaled | 1 cascade, 20 m | ASTC 6x6, 512 ground | rain off, fog low | 30 fps |
| Medium | 0.85 | 2 cascades, 30 m | 1024 | rain low | 30 fps |
| High | 1.0 | 2 cascades, 40 m | 1024-2048 | full | 45-60 fps |

## Budgets (per level, must be measured not assumed)
Draw calls <= 180, triangles <= 350k visible, texture memory <= 450 MB, runtime heap growth
<= 2 MB/min with no GC spike over 8 ms, APK base <= 200 MB, asset packs loaded per chapter.

## Compression and delivery
ASTC 6x6 default with ETC2 fallback; audio OGG q2 for beds; Addressables group per chapter;
base APK ships boot + menus + Chapter 1; later chapters as Play Asset Delivery install-time /
fast-follow packs. Never ship one oversized APK.

## Thermal and lifecycle
On `OnApplicationPause` drop to 30 fps and pause audio; on thermal status >= MODERATE lower
render scale one step and cut rain density. Never infer performance from editor or emulator.

## Validation / evidence
`docs/DEVICE_MATRIX.md` must name a physical device (model, SoC, RAM, OS, GPU) for any
performance claim. Until that exists, every Android performance statement is marked
**UNVERIFIED**. Build report must include: APK/AAB size, pack sizes, texture memory, and the
first-frame time.

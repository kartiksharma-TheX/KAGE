---
name: kage-urp-rendering
description: >
  KAGE's URP rendering contract for Unity 6: which reflection technique each surface uses,
  rain/wetness, fog, volumetric-looking atmosphere, post-processing stack and the per-platform
  switch that keeps Android viable. Use when lighting, grading or adding any visual effect.
  Not for textures (`kage-pbr-material-pipeline`) or profiling budget rules
  (`kage-android-performance`).
---

# KAGE URP rendering

## Surface -> reflection technique (decide per surface, document it)
| Surface | Technique | Why |
|---|---|---|
| Puddles, shrine pool | planar reflection, half-res, layer-masked | mirrors matter narratively |
| Mirror (Mori residence, shrine) | planar reflection + stencil clip | the reflection must be *wrong*, controlled |
| Wet asphalt (no standing water) | screen-space reflection, low quality | cheap believable sheen |
| Glass, windows | reflection probe + cubemap | SSR on glass is a per-pixel trap |
| Props/metal | reflection probe, box projection | |

Never promise "everything reflects". Each trick has a documented limitation line in
`docs/RENDERING_LIMITATIONS.md`.

## Lighting
Realtime directional (moon) + baked/APV for statics; 1 shadow-casting realtime light per zone,
supplementary point lights shadowless. Flashlight is a spot with a shadow budget of 1 and a
soft cookie. Fog: exponential height fog + local fog volumes on Android disabled.

## Rain and wetness
Rain = GPU-instanced streak particles near camera + scrolling streak shader on a screen-space
layer + splash decal ring pool. Wetness is a global float driven by weather state; material
families read it (see material pipeline). Puddle masks authored per zone, never per frame.

## Post stack (both platforms, scaled)
PC: ACES tonemap, bloom threshold 0.9, film grain, chromatic aberration 0.05, vignette,
DoF only in cinematics. Android: tonemap + vignette + grain at half resolution, no DoF, no CA.

## Validation
Frame debugger capture per zone, draw calls under budget, reflection cost measured,
and a before/after screenshot pair in the phase report for any new effect.

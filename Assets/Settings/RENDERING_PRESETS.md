# Rendering presets — PC High / Android Low

This folder holds Unity Renderer/URP assets for the two platform tiers. The presets are authored as
URP `Universal Render Pipeline/Renderer` assets + `Volume` profiles. **Authoring requires Unity**
(not available in the agent sandbox); the values below are the locked settings to apply when the
preset assets are created. Status: IMPLEMENTED NOT VERIFIED until the first CI compile imports them.

## PC High (default in editor)

- Render scale: 1.0, taa enabled
- Lighting: baked GI indoors + realtime probes; shadow distance 50 m, cascades 4
- Post: bloom, vignette, color grading, chromatic aberration (subtle), film grain
- Shadows: PCF soft, 4k shadow maps for hero lights
- Textures: 512 px authoring used at full size with detail normals

## Android Low (ARM64)

- Render scale: 0.75, taa off
- Lighting: fewer realtime lights, baked GI only; shadow distance 25 m, cascades 2
- Post: bloom + color grading only (no vignette/grain cost)
- Shadows: PCF 1 kt, 1k shadow maps
- Textures: importer override max size 512, ASTC 6×6, OGG q2 audio (per `kage-pbr-material-pipeline`
  and `kage-android-performance`)

## Folder layout (Master Brief §K)

```
Assets/
  Settings/            # URP presets, Volume profiles, renderer assets (this folder)
  Scripts/
    Core/              # framework-free state (GameState, save data)
    Player/            # Ren controller, flashlight, memory recorder
    Ai/                # KAGE observation→imitation brain, encounter director
    Puzzles/           # reflection puzzle
    Interaction/       # interaction probe
    Input/             # touch controls
    Ui/                # objective tracker, subtitles
    Editor/            # editor-only tooling
    Tests/             # EditMode / PlayMode assemblies
  Art/                 # textures, environments (procedural OBJ kit)
  Audio/               # generated score/SFX + licence-cleared recordings
  ThirdParty/          # licence manifests
```

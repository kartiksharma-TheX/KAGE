---
name: kage-pc-release
description: >
  KAGE Windows x64 release: player settings, graphics presets, controller support, save paths,
  crash/log capture, packaging and the release checklist. Use for any Windows build or settings
  change. Not for Android (`kage-android-performance`).
---

# KAGE PC release

## Player settings (Unity 6)
IL2CPP, x86_64, .NET Standard 2.1 API level, Managed Stripping Level Medium (High only after
reflection audit), incremental GC on, script debugging off, full-screen windowed default,
resizable, 1080p default, VSync on with FPS cap options 60/120/unlimited.

## Quality presets
Low / Medium / High / Cinematic, each mapped to: shadow cascade count and distance, SSAO,
SSR quality, planar reflection resolution, texture tier, particle budget, post stack additions.
Preset data lives in a ScriptableObject, not in code branches.

## Input
New Input System: `KageControls.inputactions` with two schemes (KeyboardMouse, Gamepad) and one
Android scheme (Touch). All prompts read the active scheme; no hardcoded "Press E".

## Saves and logs
Save root `%USERPROFILE%/AppData/LocalLow/<Company>/KAGE/` with atomic write (temp + rename) and
a rotation of 3 slots + autosave. Logs and crash dumps collected to `Logs/` with commit SHA and
editor version stamped at boot into `Player.log` header.

## Release checklist
1. Version string = `MAJOR.MINOR.PATCH+<short sha>` visible in the main menu.
2. Build report: editor version, packages, commit SHA, artifact size, SHA-256, log excerpt.
3. Controller hot-plug test, alt-tab, 16:10 and 21:9, 4K UI scale, save corruption recovery.
4. Artifact + hash stored; previous known-good artifact never overwritten.

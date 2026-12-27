---
name: kage-mobile-operator
description: >
  Operating KAGE when the human collaborator only has a phone: CI-first build loop, how builds
  are requested and reported, how the Android APK is installed and tested on their own device,
  and which decisions still need a human answer. Use for any request involving "build it",
  "show me", "test it", or device setup. Not for engine coding (`unity-*`).
---

# KAGE mobile operator

## Reality of the loop
The collaborator has a phone, no PC and no Unity. Therefore:
- **Android is the fastest real test path**: CI produces an APK artifact; they download it from
  the GitHub run page in the phone browser and install it (allow "install unknown apps" for the
  browser/Files app). This is genuine device testing, not emulation.
- **Windows builds** are produced and hashed, but cannot be run by them. Their evidence is the
  artifact existing plus any log excerpts; treat playtest feedback on Windows as unavailable.
- **No local edits.** Every change comes from the agent, through the repository.
- **Screenshots**: the agent cannot screenshot the running game. Evidence for visuals is in-engine
  captures that CI produces (a `-batchmode -executeMethod KageBuild.CaptureShots` step) or the
  collaborator's phone screenshots pasted into the chat.

## Build request protocol
1. Agent pushes to `arena/353b7766-kage` (never another branch).
2. `build-android.yml` runs on push (or `workflow_dispatch` from the phone: Actions → workflow →
   Run workflow).
3. Agent reads the run with `gh run list` / `gh run view --log-failed` and reports:
   run id, commit SHA, status, artifact name, size, SHA-256, install instructions.
4. If a run fails, the agent pastes the failing log lines, fixes, and re-runs. Never "should work".

## Device test card (what to ask the collaborator, one short message)
- Did the APK install? Which Android version and phone model?
- Did it reach the main menu / the slice start?
- Movement, look, interact, flashlight — which one broke?
- Frame rate feel (smooth / chunky / unplayable), phone hot after 5 minutes?
- Screenshot or screen recording if something looks wrong.

## Human-only decisions (never guess)
Licence acceptance, store accounts, signing keys, spending money, deleting work, taste calls on
art direction, and whether an ending reads correctly.

# Build setup (PC + Android) — mobile-first instructions

The collaborator works from a phone. Everything below is doable from a phone browser or the
GitHub mobile app unless marked **PC**.

## Current secret status — verified 2026-12-27 by `secrets-preflight`

| Secret | Status |
|---|---|
| `UNITY_EMAIL` | ✅ present |
| `UNITY_PASSWORD` | ✅ present |
| `UNITY_LICENSE` | ❌ **missing** — this is what blocks every Unity build |
| `UNITY_SERIAL` | not set (only needed for Plus/Pro) |

Evidence: run `52116722723`, steps `secret UNITY_EMAIL` and `secret UNITY_PASSWORD` green,
`secret UNITY_LICENSE` red. No secret values are ever printed.

## Why `UNITY_LICENSE` is the blocker

GameCI activates Unity inside the build container using a `.ulf` licence file. A Personal
licence `.ulf` is normally produced by Unity Hub on a computer. There are two legal routes:

### Route A — mobile only (try this first)
1. Phone → repository → **Actions** → `unity-license-request` → **Run workflow**.
2. When it finishes, open the run → **Artifacts** → download `unity-activation-file`
   (a small `.alf` text file).
3. Open https://license.unity3d.com/manual in the phone browser, sign in, upload the `.alf`,
   choose **Unity Personal**, download the generated `.ulf`.
4. Open the `.ulf` in any text viewer, select all, copy.
5. Phone → repository → **Settings → Secrets and variables → Actions → New repository secret**
   → name `UNITY_LICENSE`, paste the whole `.ulf` including the `<root>`/XML tags.
6. Re-run `secrets-preflight` — it must go fully green.

If step 1 fails because the upstream action was retired, use Route B.

### Route B — one-time PC (5 minutes, once ever) — ⚠️ NOT available to this owner
The owner has **only a phone, no PC**. Route B requires a computer with Unity Hub. It is recorded
here for completeness only; **Route A is the only viable path** for this owner. If Route A ever
fails because the upstream action was retired, the owner must arrange a PC (or a collaborator with
one) — it cannot be done from the phone.

> **PC required.** Install Unity Hub, sign in with the same Unity account, then
Preferences → Licenses → **Add** → *Get a free personal license*. Copy the file at
`C:\ProgramData\Unity\Unity_lic.ulf` (Windows) / `/Library/Application Support/Unity/Unity_lic.ulf`
(macOS) / `~/.local/share/unity3d/Unity/Unity_lic.ulf` (Linux) and paste its contents into the
`UNITY_LICENSE` secret. Sign out of Unity Hub afterwards so the Personal seat is released.

## The owner's build loop (phone only)

1. **Set the licence** (Route A above) — one-time.
2. Repo → **Actions** → **build-all** → **Run workflow** → pick `all` (or a single platform).
3. Watch the run in the GitHub app. Each job's **step conclusions** tell you what happened (logs
   are not downloadable from the agent sandbox, but the owner CAN open logs/artifacts from the phone
   in the GitHub app).
4. When green, download the artifact: **Artifacts → android-apk** (APK) or **windows-build**.
   Install the APK on the phone directly; that is the real device test.
5. No local Unity, no PC, no command line needed at any point.

## Editor version pin

`ProjectSettings/ProjectVersion.txt` is the single source of truth. The CI image tag is derived
from it; `6000.0.58f1` is the current planned pin (LTS, Android image published as
`unityci/editor:ubuntu-6000.0.58f1-android-4.0.0`). Changing the pin means changing that file
**and** the image version together, never one alone.

## Platform runners (why the matrix is not one job)

| Target | Runner | Reason |
|---|---|---|
| Android ARM64 (APK) | `ubuntu-latest` | NDK toolchain ships in the Linux Android image |
| Windows x64 (IL2CPP) | `windows-latest` | IL2CPP compiles with the host toolchain (MSVC) |
| Validation (no Unity) | `ubuntu-latest` | skills + manifest + asset integrity only |

## Android device testing (the honest loop)

The collaborator installs the APK from the run's Artifacts on their own phone. That is real
device testing; the agent cannot run the game or take screenshots. Every Android performance
claim therefore requires the collaborator's report (model, OS, frame-rate feel, heat).

## Known GameCI pitfalls to expect

- Unity 6 + Personal licence has a history of `Code 20110` (invalid serial) inside the container;
  if activation fails, the log will say so in the activation step — that is the signature.
- `UNITY_PASSWORD` with special characters can break activation; alphanumeric is safer.
- The first Android build downloads an 8 GB+ image; expect 20-40 minutes on a cold run.
- Artifacts are capped by repository quota; upload only APK/AAB and reports, not `Library/`.

---
name: kage-build-evidence
description: >
  Provenance for every KAGE build: commit SHA, editor and package versions, workflow run id,
  log excerpt, artifact size and SHA-256, and the rule that a build is only "verified" when the
  artifact exists and is downloadable. Use when reporting a build, publishing an artifact or
  auditing a release.
---

# KAGE build evidence

## A build is VERIFIED only if all five exist
1. A workflow run id (or local build log) for a specific commit SHA.
2. The artifact file, with size and SHA-256 computed from the downloaded file, not from the log.
3. The editor version string used, matching `ProjectSettings/ProjectVersion.txt`.
4. A test summary attached to the same run.
5. A public/private download link that was actually opened and checked.

Anything less is **IMPLEMENTED NOT VERIFIED**. Pending/queued/running workflows are never
reported as success. A failed run is reported with its error, cause and next attempt.

## Evidence record format (`docs/builds/<sha>-<platform>.md`)
```
commit: <full sha>
platform: windows-x64 | android-arm64
editor: 6000.0.xxf1
packages: <manifest.json hash>
workflow_run: <url or local log path>
artifact: <name>  size: <MB>  sha256: <hash>
tests: <passed>/<total>  failures: <list or none>
status: VERIFIED | FAILED | BLOCKED
notes: <blocker, licence, device>
```

## Rules
- Never overwrite a known-good artifact; new build, new record.
- If Unity is still running or the workflow is queued, say exactly that.
- Secrets (`UNITY_LICENSE`, keystore) are never printed, logged or committed; only their
  presence is reported.

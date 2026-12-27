---
name: kage-asset-license-auditor
description: >
  Licence gate for every KAGE asset and sound: exact source page, author, licence name/version,
  attribution, download date, SHA-256, modifications, platform use and release clearance.
  Use before any asset enters Assets/, before any public build, and when reviewing a manifest.
  Not for picking candidates (`kage-asset-scout`).
---

# KAGE asset licence auditor

## Non-negotiable
- No asset enters `Assets/` without a manifest row already written.
- "Royalty-free", "free download", "CC0", "CC-BY" and "non-commercial" are different things.
  Record the licence name **and** the licence URL **and** the date read.
- Reject: unclear terms, NC, no-redistribution, paywall circumvention, repacked/stolen
  collections, or anything whose terms we cannot keep.

## Manifest schema (both CSVs)
`asset_id, asset_name, creator, source_url, source_page, licence_name, licence_url,
attribution_text, downloaded_utc, original_filename, project_path, sha256, modifications,
platform_usage, review_status, reviewer_notes`

`review_status` is one of `cleared`, `cleared-attribution`, `pending`, `rejected`.
`platform_usage` is `pc`, `android`, or `pc+android`.

## Audit procedure
1. Open the exact asset page; copy the licence wording verbatim into `reviewer_notes`.
2. Verify the SHA-256 of the shipped file, not the downloaded archive.
3. Check attribution obligations: if any `cleared-attribution` row exists, the in-game credits
   screen must list it — a build without it fails audit.
4. Re-audit on every release: diff manifest against `Assets/`, flag orphans and unlisted files.

## Commands
```
python3 tools/kage_assets/audit.py            # verify manifests vs Assets/, hashes, licences
python3 tools/kage_assets/audit.py --strict    # fail on pending rows (required before release)
```

## Definition of done
Zero unlisted files under `Assets/`, zero `pending` rows, all hashes match, credits generated.

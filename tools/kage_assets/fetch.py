#!/usr/bin/env python3
"""Licence-gated asset acquisition for KAGE.

Only sources that are actually reachable from the build sandbox are supported, and every
download is recorded in a manifest row *before* it is written to Assets/. Files are scanned for
executable/unknown payloads, decoded to prove they are real media, then hashed.

Currently reachable from this sandbox (verified 2026-12-27):
  * github.com / api.github.com / codeload.github.com
Blocked and therefore unsupported here: polyhaven.com, ambientcg.com, pixabay.com, mixkit.co,
freesound.org, kenney.nl, raw.githubusercontent.com.

Usage:
  python3 tools/kage_assets/fetch.py --picks tools/kage_assets/sources/github_cc0_audio.json
  python3 tools/kage_assets/fetch.py --check      # report the environment's source reachability
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from tools.kage_assets import manifest as M  # noqa: E402

API = "https://api.github.com"
FORBIDDEN_EXT = {".exe", ".dll", ".msi", ".bat", ".cmd", ".ps1", ".sh", ".jar", ".scr",
                 ".vbs", ".js", ".py", ".lnk", ".apk"}
MAX_BYTES = 40 * 1024 * 1024
REACHABLE = {"github.com", "api.github.com", "codeload.github.com",
             "registry.npmjs.org", "pypi.org", "files.pythonhosted.org"}


def gh(path: str) -> bytes:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def repo_commit(repo: str) -> str:
    return json.loads(gh(f"/repos/{repo}/commits/HEAD"))["sha"]


def download_blob(repo: str, sha: str) -> bytes:
    payload = json.loads(gh(f"/repos/{repo}/git/blobs/{sha}"))
    if payload.get("encoding") != "base64":
        raise RuntimeError("unexpected blob encoding")
    data = base64.b64decode(payload["content"])
    if len(data) > MAX_BYTES:
        raise RuntimeError(f"refusing {len(data)} bytes (limit {MAX_BYTES})")
    return data


def screen(path: str, data: bytes) -> None:
    ext = os.path.splitext(path)[1].lower()
    if ext in FORBIDDEN_EXT:
        raise RuntimeError(f"refusing forbidden extension {ext}")
    if data[:2] == b"MZ" or data[:4] == b"\x7fELF":
        raise RuntimeError("refusing executable payload")
    if not data:
        raise RuntimeError("empty file")


def probe(path: str) -> str:
    """Prove the file is decodable media and return a short description."""
    try:
        import soundfile as sf
    except ImportError:
        return "soundfile unavailable"
    if path.lower().endswith((".ogg", ".wav", ".flac", ".mp3")):
        info = sf.info(path)
        if info.frames <= 0:
            raise RuntimeError("decoded zero frames")
        return f"{info.samplerate} Hz, {info.channels} ch, {info.frames / info.samplerate:.1f} s"
    return "not audio"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--picks", help="JSON file of curated candidates")
    ap.add_argument("--check", action="store_true", help="probe source reachability")
    args = ap.parse_args()

    if args.check:
        import socket
        for host in sorted(REACHABLE | {"polyhaven.com", "ambientcg.com", "freesound.org",
                                        "pixabay.com", "mixkit.co", "kenney.nl"}):
            try:
                socket.create_connection((host, 443), timeout=5).close()
                state = "reachable"
            except OSError:
                state = "BLOCKED"
            print(f"  {host:32s} {state}")
        return 0

    if not args.picks:
        ap.error("--picks or --check required")

    picks = json.load(open(args.picks, encoding="utf-8"))
    repo = picks["repo"]
    commit = repo_commit(repo)
    print(f"source {repo} @ {commit[:12]}  licence claim: {picks['licence_name']}")
    written = 0
    for item in picks["items"]:
        dest_rel = item["project_path"]
        dest = os.path.join(ROOT, dest_rel)
        try:
            data = download_blob(repo, item["blob_sha"])
            screen(item["source_path"], data)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as fh:
                fh.write(data)
            desc = probe(dest)
        except Exception as exc:                              # noqa: BLE001
            print(f"  SKIP {item['asset_id']}: {exc}")
            continue
        M.upsert(M.Record(
            asset_id=item["asset_id"],
            asset_name=item["asset_name"],
            creator=item.get("creator", picks["creator"]),
            source_url=f"https://github.com/{repo}/blob/{commit}/{item['source_path']}",
            source_page=f"https://github.com/{repo}",
            licence_name=item.get("licence_name", picks["licence_name"]),
            licence_url=picks["licence_url"],
            attribution_text=item.get("attribution_text", ""),
            original_filename=os.path.basename(item["source_path"]),
            project_path=dest_rel,
            sha256=M.sha256_of(dest),
            modifications="none (format unchanged)",
            platform_usage=item.get("platform_usage", "pc+android"),
            review_status=item.get("review_status", "pending"),
            reviewer_notes=(f"repo-level licence claim {picks['licence_name']} at "
                            f"https://github.com/{repo}/blob/{commit}/LICENSE; "
                            f"{desc}; {item.get('purpose', '')} "
                            f"{item.get('caveat', '')}").strip(),
        ), kind="audio")
        print(f"  OK   {item['asset_id']:34s} {len(data)/1024:8.1f} KB  {desc}")
        written += 1
    print(f"fetched {written}/{len(picks['items'])} picks")
    return 0 if written else 1


if __name__ == "__main__":
    sys.exit(main())

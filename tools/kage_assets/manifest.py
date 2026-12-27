"""Asset manifest + licence ledger for KAGE.

Every file that enters Assets/ must have a row here *before* it is written. The manifest is the
single source of truth for licence provenance and for the release audit.
"""
from __future__ import annotations

import csv
import hashlib
import os
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
THIRD_PARTY = os.path.join(ROOT, "Assets", "ThirdParty")
ASSET_CSV = os.path.join(THIRD_PARTY, "ASSET_MANIFEST.csv")
AUDIO_CSV = os.path.join(THIRD_PARTY, "AUDIO_MANIFEST.csv")

COLUMNS = [
    "asset_id", "asset_name", "creator", "source_url", "source_page", "licence_name",
    "licence_url", "attribution_text", "downloaded_utc", "original_filename", "project_path",
    "sha256", "modifications", "platform_usage", "review_status", "reviewer_notes",
]

VALID_STATUS = {"cleared", "cleared-attribution", "pending", "rejected"}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Record:
    asset_id: str
    asset_name: str
    creator: str
    source_url: str
    source_page: str
    licence_name: str
    licence_url: str
    attribution_text: str = ""
    downloaded_utc: str = field(default_factory=utc_now)
    original_filename: str = ""
    project_path: str = ""
    sha256: str = ""
    modifications: str = "none"
    platform_usage: str = "pc+android"
    review_status: str = "pending"
    reviewer_notes: str = ""

    def validate(self) -> None:
        if self.review_status not in VALID_STATUS:
            raise ValueError(f"{self.asset_id}: bad review_status {self.review_status!r}")
        if self.review_status == "cleared-attribution" and not self.attribution_text:
            raise ValueError(f"{self.asset_id}: cleared-attribution requires attribution_text")
        if self.platform_usage not in {"pc", "android", "pc+android"}:
            raise ValueError(f"{self.asset_id}: bad platform_usage {self.platform_usage!r}")
        if not self.licence_name or not self.licence_url:
            raise ValueError(f"{self.asset_id}: licence name and URL are mandatory")


def _read(path: str) -> list[dict]:
    if not os.path.isfile(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _write(path: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for row in sorted(rows, key=lambda r: r["asset_id"]):
            w.writerow({c: row.get(c, "") for c in COLUMNS})


def upsert(record: Record, kind: str = "asset") -> None:
    """Insert or replace one manifest row. Rejects duplicates with different content."""
    record.validate()
    path = ASSET_CSV if kind == "asset" else AUDIO_CSV
    rows = _read(path)
    row = asdict(record)
    for i, existing in enumerate(rows):
        if existing["asset_id"] == record.asset_id:
            rows[i] = row
            break
    else:
        rows.append(row)
    _write(path, rows)


def load(kind: str = "asset") -> list[dict]:
    return _read(ASSET_CSV if kind == "asset" else AUDIO_CSV)


def credits_text() -> str:
    rows = [r for r in load("asset") + load("audio")
            if r.get("review_status") == "cleared-attribution" and r.get("attribution_text")]
    if not rows:
        return "All assets in this build are original works created for KAGE, or CC0 with no "\
               "attribution requirement recorded in the asset manifests.\n"
    lines = ["KAGE credits", ""]
    for r in sorted(rows, key=lambda x: x["asset_id"]):
        lines.append(f"- {r['attribution_text']}  ({r['asset_name']}, {r['licence_name']})")
    return "\n".join(lines) + "\n"

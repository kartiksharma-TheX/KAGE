#!/usr/bin/env python3
"""KAGE skill installation auditor.

Verifies that the installed Agent Skills collection is complete and well formed,
that the router exists, that every installed skill declares the required
frontmatter fields, that the lockfile matches what is on disk, and that the
KAGE project-local skill gaps listed in the Asset Acquisition Pack are covered.

Exit code 0 = all required checks passed. Exit code 1 = at least one failure.
Writes docs/SKILLS_INSTALL_REPORT.md.
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_ROOT = os.path.join(ROOT, ".agents", "skills")
LOCK = os.path.join(ROOT, "skills-lock.json")
REPORT = os.path.join(ROOT, "docs", "SKILLS_INSTALL_REPORT.md")

# Skills that must be present for the KAGE Unity work path (Asset Pack section 1).
REQUIRED_PUBLIC = [
    "router", "unity-csharp-scripting", "unity-input-system", "unity-physics",
    "unity-animation", "unity-scriptableobjects", "unity-navmesh",
    "unity-build-pipeline", "unity-build-size", "create-game-assets",
    "game-visuals", "game-ai", "ai-behavior-trees-utility-ai", "dialogue-systems",
    "save-systems", "audio-design", "shader-programming", "level-design",
    "input-systems", "game-ui-ux", "camera-systems", "performance-optimization",
    "puzzle", "visual-novel", "game-loop",
    # Official Unity Technologies skills + production art/orchestration collections
    "unity-pipeline", "unity-cli", "unity-package-management", "urp-postprocessing",
    "analyze-profiler-captures", "blender-core", "blender-character-rigging",
    "blender-facial-shapekeys", "blender-pbr-materials", "blender-retopology-uv",
    "photorealistic-materials", "multi-agent-orchestrator", "unity-export",
    "horror-style", "vfx-fx", "character-artist",
]

# KAGE project-local skills (Asset Pack section 2) that we must author ourselves.
REQUIRED_KAGE = [
    "kage-horror-narrative", "kage-japanese-environment-art",
    "kage-blender-asset-pipeline", "kage-pbr-material-pipeline",
    "kage-asset-license-auditor", "kage-asset-scout", "kage-character-production",
    "kage-procedural-audio", "kage-voice-localization", "kage-urp-rendering",
    "kage-android-performance", "kage-pc-release", "kage-gameplay-qa",
    "kage-cinematic-pipeline", "kage-build-evidence", "kage-parallel-workstreams",
    "kage-mobile-operator",
]

# Engines that must not leak into the Unity implementation path.
OFF_PATH_ENGINES = ("godot-", "unreal-", "roblox-", "bevy-", "defold-", "love2d-",
                    "ebitengine-", "phaser-", "pixijs-", "threejs-", "pygame-")


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    data, key = {}, None
    for raw in block.splitlines():
        if not raw.strip():
            continue
        if re.match(r"^[A-Za-z_][\w-]*:", raw):
            key, _, val = raw.partition(":")
            key, val = key.strip(), val.strip()
            data[key] = val
        elif key:
            data[key] = (data[key] + " " + raw.strip()).strip()
    return data


def main() -> int:
    failures, warnings, skills = [], [], {}

    if not os.path.isdir(SKILL_ROOT):
        print(f"FATAL: skill root {SKILL_ROOT} missing")
        return 1

    for name in sorted(os.listdir(SKILL_ROOT)):
        path = os.path.join(SKILL_ROOT, name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        fm = parse_frontmatter(text)
        skills[name] = {
            "declared_name": fm.get("name", ""),
            "has_description": bool(fm.get("description")),
            "lines": text.count("\n") + 1,
            "bytes": len(text.encode()),
            "has_headings": "##" in text,
        }
        if fm.get("name") != name:
            failures.append(f"{name}: frontmatter name '{fm.get('name')}' != directory name")
        if not fm.get("description"):
            failures.append(f"{name}: missing description")
        if len(text.encode()) < 200:
            failures.append(f"{name}: SKILL.md is suspiciously small ({len(text.encode())} B)")

    for req in REQUIRED_PUBLIC:
        if req not in skills:
            failures.append(f"missing required public skill: {req}")
    for req in REQUIRED_KAGE:
        if req not in skills:
            failures.append(f"missing KAGE project-local skill: {req}")

    if "router" in skills and skills["router"]["lines"] < 30:
        failures.append("router skill looks truncated")

    # Lockfile integrity: every locked skill must exist with the recorded source commit.
    commit = "unknown"
    if os.path.isfile(LOCK):
        lock = json.load(open(LOCK, encoding="utf-8")).get("skills", {})
        for name, meta in lock.items():
            if name not in skills:
                failures.append(f"lockfile lists '{name}' but it is not installed")
        commits = {m.get("commit") for m in lock.values()}
        commit = commits.pop() if len(commits) == 1 else "mixed"
    else:
        failures.append("skills-lock.json missing (installation is not pinned)")

    off_path = [s for s in skills if s.startswith(OFF_PATH_ENGINES)]
    if off_path:
        warnings.append(
            "non-Unity engine skills are installed but must NOT be loaded for KAGE work: "
            + ", ".join(off_path)
        )

    manual = {}
    manual_path = os.path.join(ROOT, "skills-manual.json")
    if os.path.isfile(manual_path):
        manual = json.load(open(manual_path, encoding="utf-8")).get("skills", {})
        for name in manual:
            if name not in skills:
                failures.append(f"manual-locked skill '{name}' missing from disk")

    total = len(skills)
    if total > 500:
        failures.append(f"skill count {total} exceeds the 500 ceiling")

    kage = [s for s in skills if s.startswith("kage-")]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    status = "PASS" if not failures else "FAIL"
    lines = [
        "# Skills installation report",
        "",
        f"Generated by `tools/verify_skills.py` — **{status}** — {now}",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Skill root | `.agents/skills/` |",
        f"| Installed SKILL.md files | {total} |",
        f"| Public collection | {total - len(kage)} |",
        f"| KAGE project-local | {len(kage)} |",
        f"| Manually cherry-picked (recorded) | {len(manual)} |",
        f"| Pinned source commit | `{commit}` |",
        f"| Router present | {'yes' if 'router' in skills else 'no'} |",
        f"| Required public skills found | {sum(1 for r in REQUIRED_PUBLIC if r in skills)}/{len(REQUIRED_PUBLIC)} |",
        f"| Required KAGE skills found | {sum(1 for r in REQUIRED_KAGE if r in skills)}/{len(REQUIRED_KAGE)} |",
        f"| Failures | {len(failures)} |",
        f"| Warnings | {len(warnings)} |",
        "",
        "## Failures",
        "",
    ]
    lines += [f"- {f}" for f in failures] or ["- none"]
    lines += ["", "## Warnings", ""]
    lines += [f"- {w}" for w in warnings] or ["- none"]
    lines += ["", "## Installed skills (size in lines of SKILL.md)", "", "| Skill | Lines | Description |", "|---|---|---|"]
    for name in sorted(skills):
        d = "yes" if skills[name]["has_description"] else "**no**"
        lines.append(f"| `{name}` | {skills[name]['lines']} | {d} |")
    lines.append("")

    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(f"{status}: {total} skills ({len(kage)} kage-local), commit {commit}, "
          f"{len(failures)} failures, {len(warnings)} warnings -> {os.path.relpath(REPORT, ROOT)}")
    for f in failures:
        print("  FAIL:", f)
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())

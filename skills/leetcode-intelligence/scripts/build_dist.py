#!/usr/bin/env python3
"""Build release artifacts into dist/: the runtime skill zip and a lite prompt for web UIs (zero dependencies)."""
from __future__ import annotations

import hashlib
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LITE_MAX = 6000
RUNTIME = ("SKILL.md", "LICENSE", "README.md", "INSTALLATION.md", "RESULTS.md", "PROOF.md", "SECURITY.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md")
RUNTIME_DIRS = ("references", "scripts", "data", "adapters", "assets")
TEXT_SUFFIXES = {".md", ".py", ".json", ".txt", ".yml", ".yaml", ".ps1", ".cff", ".toml", ""}
EXTRA = ("evals/README.md", "tests/scenarios.md", "tests/evals.json", "tests/evaluation-rubric.md")


def version() -> str:
    m = re.search(r'^\s*version:\s*"([^"]+)"', (ROOT / "SKILL.md").read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit("version not found in SKILL.md")
    return m.group(1)


def section(text: str, start: str, end: str | None) -> str:
    a = text.index(start)
    b = text.index(end, a) if end else len(text)
    return text[a:b].strip()


def lite_prompt() -> str:
    body = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[2]
    tf = re.sub(r"\s*\(details[^)]*\)", "", section(body, "## 3. Think-First Loop", "## 4. Staged Explain"))
    parts = [
        "# LeetCode Intelligence (lite)",
        "",
        "Teach the learner to solve algorithmic problems independently. Never solve the problem for them.",
        "",
        section(body, "## 1. Non-Negotiables", "## 2. Router"),
        "",
        tf,
        "",
        section(body, "## 4. Staged Explain", "## 5. Memory"),
        "",
        "## 5. Modes & Commands",
        "- `dry run`: trace exact learner code on 3-5 items; stop at earliest invariant break.",
        "- `debrief`: verify correctness and Big-O separately, output Pattern Card + constraint-twist follow-up.",
        "- `review` (no code): ask 1 diagnostic question on a due/weak pattern first, then 1 constraint-twist transfer problem.",
        "- `mock interview`: withhold unstated constraints, ask approach before code, score without fake timers.",
        "- Never invent LeetCode problem numbers or unverified URLs/runs/memories.",
        "- Commands: more hint, reveal, dry run, debrief, teach me <pattern>, review, mock interview, visualize, save state, resume from: <block>.",
        "- State fields (`save state`): problem, language, pattern, hint_level, learning_style, strong_patterns, weak_patterns, pattern_levels, anchors, policy, progress, gaps.",
    ]
    text = "\n".join(parts) + "\n"
    if len(text) > LITE_MAX:
        raise SystemExit(f"lite prompt is {len(text)} chars (max {LITE_MAX})")
    return text


def build(out: Path | None = None) -> dict[str, str]:
    out = out or ROOT / "dist"
    out.mkdir(exist_ok=True)
    lite = out / "lite-prompt.md"
    with lite.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(lite_prompt())
    zpath = out / f"leetcode-intelligence-skill-{version()}.zip"
    root_resolved = ROOT.resolve()
    files = [ROOT / f for f in RUNTIME + EXTRA]
    for d in RUNTIME_DIRS:
        files += [
            p for p in sorted((ROOT / d).rglob("*"))
            if not p.is_symlink() and p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc" and p.resolve().is_relative_to(root_resolved)
        ]
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(set(files)):
            if f.is_symlink() or not f.resolve().is_relative_to(root_resolved):
                continue
            info = zipfile.ZipInfo(f"leetcode-intelligence/{f.relative_to(ROOT).as_posix()}", date_time=(2026, 12, 13, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            data = f.read_bytes()
            if f.suffix.lower() in TEXT_SUFFIXES:
                data = data.replace(b"\r\n", b"\n")
            z.writestr(info, data)
    return {"zip": str(zpath), "sha256": hashlib.sha256(zpath.read_bytes()).hexdigest(), "lite_chars": str(len(lite.read_text(encoding='utf-8')))}


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    for k, v in build().items():
        print(f"{k}: {v}")
    sys.exit(0)

#!/usr/bin/env python3
"""Estimated tokens loaded per mode, now versus a git baseline (zero dependencies; tokens = words x 1.35).

  python scripts/context_report.py --baseline v3.0.0
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# v3 loading rules, taken from the v3 SKILL.md router (Standard/Explain/Deep rows).
V3_MODES = {
    "quick": [], "coach": ["references/hint-engine.md"], "review": ["references/code-review.md", "references/hint-engine.md"],
    "explain": ["references/learner-memory.md", "references/problem-analysis.md", "references/visual-media.md", "references/language-utilities.md"],
    "drill": ["references/hint-engine.md", "references/learner-memory.md"], "mock": ["references/orchestration.md"],
}


def tok(text: str) -> int:
    return round(len(text.split()) * 1.35)


def now_tokens() -> dict[str, int]:
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import eval_runner
    base = tok((ROOT / "SKILL.md").read_text(encoding="utf-8"))
    return {m: base + sum(tok((ROOT / f).read_text(encoding="utf-8")) for f in files) for m, files in eval_runner.MODE_FILES.items()}


def git_show(ref: str, path: str) -> str:
    return subprocess.run(
        ["git", "-c", "safe.directory=*", "-C", str(ROOT), "show", f"{ref}:./{path}"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    ).stdout


def baseline_tokens(ref: str) -> dict[str, int]:
    base = tok(git_show(ref, "SKILL.md"))
    return {m: base + sum(tok(git_show(ref, f)) for f in files) for m, files in V3_MODES.items()}


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("--baseline"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cur = now_tokens()
    try:
        old = baseline_tokens(a.baseline) if a.baseline else {}
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: git baseline {a.baseline!r} lookup failed: {exc.stderr.strip() or exc}", file=sys.stderr)
        return 1
    if a.json:
        print(json.dumps({"now": cur, "baseline": old}, indent=2)); return 0
    print("| Mode | Baseline tokens | Now tokens | Change |\n|---|---|---|---|")
    for m, v in cur.items():
        o = old.get(m)
        print(f"| {m} | {o if o is not None else '-'} | {v} | {'-' if o is None else f'{(v - o) / o * 100:+.0f}%'} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Re-verify data/problem-map.json against a public problem-folder listing (needs git + network).

Usage: python scripts/verify_problem_map.py [--repo URL]
Clones only the file listing (no file contents) and checks that every problem
number has a folder whose slug matches the slugified title.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

DEFAULT_REPO = "https://github.com/neetcode-gh/leetcode.git"
DATA = Path(__file__).resolve().parent.parent / "data" / "problem-map.json"


def _handle_remove_readonly(func, path, _exc_info) -> None:
    os.chmod(path, stat.S_IWRITE)
    func(path)


def validate_repo_url(repo: str) -> str:
    if not repo or repo.startswith("-"):
        raise ValueError(f"Invalid repository URL: {repo!r}")
    parsed = urllib.parse.urlparse(repo)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Repository URL must use https://: {repo!r}")
    return repo


def slugify(title: str) -> str:
    t = re.sub(r"[^a-z0-9 \-]", "", title.lower())
    return re.sub(r"[ \-]+", "-", t).strip("-")


def listing_slugs(repo: str) -> dict[int, set[str]]:
    validate_repo_url(repo)
    tmp = tempfile.mkdtemp(prefix="lc_verify_")
    try:
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--", repo, tmp], check=True)
        out = subprocess.run(["git", "-C", tmp, "ls-tree", "-r", "--name-only", "HEAD"], check=True, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    finally:
        shutil.rmtree(tmp, onerror=_handle_remove_readonly)
    found: dict[int, set[str]] = {}
    for line in out.splitlines():
        m = re.search(r"(?:^|/)(\d{4})-([a-z0-9\-]+)(?:\.[a-z]+|/|$)", line)
        if m:
            found.setdefault(int(m.group(1)), set()).add(m.group(2))
    return found


def check(problems: list[dict], slugs: dict[int, set[str]]) -> list[str]:
    return [f"{p['id']} {p['title']!r}: slug {slugify(p['title'])!r} not found" for p in problems if slugify(p["title"]) not in slugs.get(p["id"], set())]


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=DEFAULT_REPO)
    args = ap.parse_args(argv)
    try:
        problems = json.loads(DATA.read_text(encoding="utf-8"))["problems"]
        bad = check(problems, listing_slugs(args.repo))
    except (ValueError, subprocess.SubprocessError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    for b in bad:
        print("MISMATCH:", b, file=sys.stderr)
    print(f"verified {len(problems) - len(bad)}/{len(problems)} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())

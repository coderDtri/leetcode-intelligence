#!/usr/bin/env python3
"""Verified practice-problem lookup and pattern graph (zero dependencies).

Transfer questions must come from this map so the coach never invents problems.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

DATA = Path(__file__).resolve().parent.parent / "data"


def _is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def _norm_slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")


def load(data_dir: Path = DATA) -> tuple[dict[str, Any], dict[str, Any]]:
    pm = json.loads((data_dir / "problem-map.json").read_text(encoding="utf-8"))
    pg = json.loads((data_dir / "pattern-graph.json").read_text(encoding="utf-8"))
    return pm, pg


def validate(pm: dict[str, Any], pg: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    pats = pg.get("patterns", {})
    for name, p in pats.items():
        for pre in p.get("prerequisites", []):
            if pre not in pats:
                errs.append(f"pattern {name}: unknown prerequisite {pre}")
        for key in ("name", "signal", "invariant", "rule_out", "pitfall"):
            if not str(p.get(key, "")).strip():
                errs.append(f"pattern {name}: missing {key}")
        if p.get("tier") not in (1, 2, 3) or not _is_int(p.get("tier")):
            errs.append(f"pattern {name}: tier must be 1..3")
    state: dict[str, int] = {}

    def visit(n: str, trail: tuple[str, ...]) -> None:
        if state.get(n) == 1:
            errs.append("prerequisite cycle: " + " -> ".join(trail + (n,)))
            return
        if state.get(n) == 2 or n not in pats:
            return
        state[n] = 1
        for pre in pats[n].get("prerequisites", []):
            visit(pre, trail + (n,))
        state[n] = 2

    for n in pats:
        visit(n, ())
    ids: set[int] = set()
    problems = pm.get("problems", [])
    for pr in problems:
        pid = pr.get("id")
        if not _is_int(pid) or pid <= 0 or pid in ids:
            errs.append(f"problem id invalid or duplicate: {pid!r}")
            continue
        ids.add(pid)
        if not str(pr.get("title", "")).strip():
            errs.append(f"problem {pid}: empty title")
        if pr.get("tier") not in (1, 2, 3) or not _is_int(pr.get("tier")):
            errs.append(f"problem {pid}: tier must be 1..3")
        if not pr.get("patterns"):
            errs.append(f"problem {pid}: needs at least one pattern")
        for p in pr.get("patterns", []):
            if p not in pats:
                errs.append(f"problem {pid}: unknown pattern {p}")
    for pr in problems:
        for c in pr.get("cousins", []):
            if c not in ids:
                errs.append(f"problem {pr.get('id')}: cousin {c} not in map")
            if c == pr.get("id"):
                errs.append(f"problem {pr.get('id')}: cousin of itself")
    return errs


def ladder(pm: dict[str, Any], pattern: str) -> list[dict[str, Any]]:
    slug = _norm_slug(pattern)
    rows = [p for p in pm["problems"] if slug in p["patterns"]]
    return sorted(rows, key=lambda p: (p["tier"], p["id"]))


def next_problem(pm: dict[str, Any], pattern: str, level: int, solved: set[int]) -> dict[str, Any] | None:
    """Pick the first unsolved problem just above the learner's level (tier 1 for 0-1, 2 for 2-3, 3 for 4-5)."""
    want = 1 if level <= 1 else 2 if level <= 3 else 3
    rows = [p for p in ladder(pm, pattern) if p["id"] not in solved]
    if not rows:
        return None
    rows.sort(key=lambda p: (abs(p["tier"] - want), p["tier"], p["id"]))
    return rows[0]


def cousins(pm: dict[str, Any], pid: int) -> list[dict[str, Any]]:
    by_id = {p["id"]: p for p in pm["problems"]}
    return [by_id[c] for c in by_id.get(pid, {}).get("cousins", []) if c in by_id]


def cards(pg: dict[str, Any]) -> str:
    out = ["# Pattern cards", "", "Generated from `data/pattern-graph.json`. Edit the JSON, not this file.", ""]
    for key, p in pg["patterns"].items():
        out += [f"## {p['name']} (`{key}`)", f"- Recognition signal: {p['signal']}", f"- Key invariant: {p['invariant']}",
                f"- When it fails: {p['rule_out']}", f"- Common pitfall: {p['pitfall']}", ""]
    return "\n".join(out)


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    p = sub.add_parser("ladder"); p.add_argument("--pattern", required=True)
    p = sub.add_parser("next"); p.add_argument("--pattern", required=True); p.add_argument("--level", type=int, default=0)
    p.add_argument("--solved", default="", help="comma-separated problem ids already solved")
    p = sub.add_parser("cousin"); p.add_argument("--id", type=int, required=True)
    sub.add_parser("cards")
    return ap


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    pm, pg = load()
    if args.cmd == "validate":
        errs = validate(pm, pg)
        for e in errs:
            print("FAIL:", e, file=sys.stderr)
        if not errs:
            print(f"OK: {len(pm['problems'])} problems, {len(pg['patterns'])} patterns")
        return 1 if errs else 0
    if args.cmd == "ladder":
        print(json.dumps(ladder(pm, args.pattern), indent=2)); return 0
    if args.cmd == "next":
        try:
            solved = {int(x) for x in args.solved.split(",") if x.strip()}
        except ValueError as exc:
            print(f"ERROR: invalid --solved id list: {exc}", file=sys.stderr)
            return 1
        res = next_problem(pm, args.pattern, args.level, solved)
        print(json.dumps({"problem": res, "fallback": None if res else "Modify a constraint of a solved problem instead of naming a new one."}, indent=2))
        return 0
    if args.cmd == "cousin":
        print(json.dumps(cousins(pm, args.id), indent=2)); return 0
    if args.cmd == "cards":
        print(cards(pg)); return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

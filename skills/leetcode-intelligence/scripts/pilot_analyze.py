#!/usr/bin/env python3
"""Analyse a pre/post pilot CSV (zero dependencies).

Columns: learner_id,phase,problem_id,independent,hint_level,minutes   (phase: pre|post)
"""
from __future__ import annotations

import argparse
import csv
import math
import random
import statistics
import sys
from math import comb
from pathlib import Path
from typing import Any


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        need = {"learner_id", "phase", "problem_id", "independent"}
        if not reader.fieldnames or not need <= set(reader.fieldnames):
            raise ValueError(f"CSV needs columns {sorted(need)}")
        rows = list(reader)
    if not rows:
        raise ValueError("CSV contains no data rows")
    for r in rows:
        if r["phase"] not in ("pre", "post") or r["independent"] not in ("0", "1"):
            raise ValueError(f"bad row: {r}")
    return rows


def sign_test_p(improved: int, worse: int) -> float:
    n = improved + worse
    if n == 0:
        return 1.0
    k = min(improved, worse)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def analyse(rows: list[dict[str, str]]) -> dict[str, Any]:
    by: dict[str, dict[str, list[int]]] = {}
    mins_by: dict[str, dict[str, list[float]]] = {}
    hints_by: dict[str, list[int]] = {}
    for r in rows:
        lid = r["learner_id"].strip()
        if not lid:
            raise ValueError("blank learner_id")
        by.setdefault(lid, {"pre": [], "post": []})[r["phase"]].append(int(r["independent"]))
        m_raw = (r.get("minutes") or "").strip()
        if m_raw:
            m_val = float(m_raw)
            if not math.isfinite(m_val) or m_val < 0:
                raise ValueError(f"invalid minutes: {m_raw!r}")
            mins_by.setdefault(lid, {"pre": [], "post": []})[r["phase"]].append(m_val)
        h_raw = (r.get("hint_level") or "").strip()
        if r["phase"] == "post" and h_raw:
            h_val = int(h_raw)
            if not 0 <= h_val <= 4:
                raise ValueError(f"invalid hint_level: {h_raw!r}")
            hints_by.setdefault(lid, []).append(h_val)
    paired_ids = [lid for lid, v in by.items() if v["pre"] and v["post"]]
    deltas = [sum(by[lid]["post"]) / len(by[lid]["post"]) - sum(by[lid]["pre"]) / len(by[lid]["pre"]) for lid in paired_ids]
    imp, worse = sum(d > 0 for d in deltas), sum(d < 0 for d in deltas)
    pre = [sum(by[lid]["pre"]) / len(by[lid]["pre"]) for lid in paired_ids]
    post = [sum(by[lid]["post"]) / len(by[lid]["post"]) for lid in paired_ids]
    mins_pre = [m for lid in paired_ids for m in mins_by.get(lid, {}).get("pre", ())]
    mins_post = [m for lid in paired_ids for m in mins_by.get(lid, {}).get("post", ())]
    hints = [h for lid in paired_ids for h in hints_by.get(lid, ())]
    return {"learners_with_both_phases": len(deltas), "mean_pre": statistics.mean(pre) if pre else None, "mean_post": statistics.mean(post) if post else None,
            "mean_change": statistics.mean(deltas) if deltas else None, "improved": imp, "same": len(deltas) - imp - worse, "worse": worse,
            "sign_test_p": sign_test_p(imp, worse), "median_minutes_pre": statistics.median(mins_pre) if mins_pre else None,
            "median_minutes_post": statistics.median(mins_post) if mins_post else None, "mean_post_hint_level": statistics.mean(hints) if hints else None}


def report(res: dict[str, Any], synthetic: bool = False) -> str:
    f = lambda x, d=2: "n/a" if x is None else (f"{x:.{d}f}" if isinstance(x, float) else str(x))  # noqa: E731
    head = ["# Pilot analysis", ""]
    if synthetic:
        head += ["> **SYNTHETIC DEMO DATA. These numbers are generated and prove nothing about the skill.**", ""]
    return "\n".join(head + [f"- Learners with both phases: {res['learners_with_both_phases']}", f"- Independent-solve rate pre: {f(res['mean_pre'])}, post: {f(res['mean_post'])}",
        f"- Mean paired change: {f(res['mean_change'])}", f"- Improved / same / worse: {res['improved']} / {res['same']} / {res['worse']}",
        f"- Exact two-sided sign test p-value (ties ignored): {f(res['sign_test_p'], 4)}", f"- Median minutes pre / post: {f(res['median_minutes_pre'], 1)} / {f(res['median_minutes_post'], 1)}",
        f"- Mean hint level in post sessions: {f(res['mean_post_hint_level'])}", ""])


def demo(path: Path, seed: int = 7) -> None:
    rng = random.Random(seed)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["learner_id", "phase", "problem_id", "independent", "hint_level", "minutes"])
        for i in range(20):
            for phase, p in (("pre", 0.35), ("post", 0.5)):
                for j in range(6):
                    w.writerow([f"L{i:02d}", phase, 1000 + j, int(rng.random() < p), rng.randint(0, 3) if phase == "post" else "", rng.randint(10, 45)])


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path); ap.add_argument("--demo", action="store_true", help="write SYNTHETIC data to the given path, then analyse it")
    args = ap.parse_args(argv)
    try:
        if args.demo:
            demo(args.csv)
        print(report(analyse(read_rows(args.csv)), synthetic=args.demo))
    except (ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr); return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

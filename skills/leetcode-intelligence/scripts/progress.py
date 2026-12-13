#!/usr/bin/env python3
"""Spaced review, attempt log, confirmed-mistake log and independence stats.

Works on the same learner-memory JSON as learner_memory.py (schema 4.0.0).
Zero dependencies. All dates are ISO (YYYY-MM-DD); --today exists for tests.
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import learner_memory as lm  # noqa: E402

OUTCOMES = ("solved", "revealed", "failed")
CAUSES = ("reasoning", "pattern-recognition", "implementation", "reading", "math", "off-by-one", "state-tracking")
LOG_CAP = 200
CODE_REVEAL = ("never", "after_solve")
MAX_INTERVAL_DAYS = 365


def quality(outcome: str, hint_level: int) -> int:
    """SM-2 style recall quality 0..5 from how independently the learner worked."""
    if outcome == "solved":
        return (5, 4, 3, 3, 2)[max(0, min(4, hint_level))]
    return 1 if outcome == "revealed" else 0


def schedule(entry: dict[str, Any], q: int, today: date) -> None:
    ef = float(entry.get("ease_factor", 2.5))
    streak = int(entry.get("streak", 0))
    prev = int(entry.get("interval_days", 0))
    if q < 3:
        streak, interval = 0, 1
    else:
        streak += 1
        interval = 1 if streak == 1 else 3 if streak == 2 else max(prev + 1, round(prev * ef))
        interval = min(interval, MAX_INTERVAL_DAYS)
    ef = min(3.5, max(1.3, ef + 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)))
    entry.update(ease_factor=round(ef, 3), streak=streak, interval_days=interval,
                 last_seen=today.isoformat(), next_review=(today + timedelta(days=interval)).isoformat())


def _entry(profile: dict[str, Any], slug: str) -> dict[str, Any]:
    return profile["patterns"].setdefault(slug, {"level": 0, "depth": "surface", "ease": "moderate", "anchors": [], "pitfalls": [], "updated_at": lm.utc_now()})


def _cap(lst: list[Any]) -> None:
    del lst[:-LOG_CAP]


def record_attempt(profile: dict[str, Any], pattern: str, outcome: str, hint_level: int = 0, explained_back: bool = False,
                   predicted: str | None = None, actual: str | None = None, problem: str | None = None, today: date | None = None,
                   transfer_passed: bool = False, problem_id: int | None = None) -> dict[str, Any]:
    if outcome not in OUTCOMES:
        raise ValueError(f"outcome must be one of {OUTCOMES}")
    if isinstance(hint_level, bool) or not 0 <= hint_level <= 4:
        raise ValueError("hint level must be 0..4")
    if (predicted is None) != (actual is None):
        raise ValueError("pass both --predicted and --actual together")
    if problem_id is not None and (isinstance(problem_id, bool) or problem_id <= 0):
        raise ValueError("problem_id must be a positive integer")
    today = today or date.today()
    slug = lm.normalize_slug(pattern)
    e = _entry(profile, slug)
    e["attempts"] = int(e.get("attempts", 0)) + 1
    if outcome == "solved":
        e["solves"] = int(e.get("solves", 0)) + 1
        if problem_id is not None:
            solved_ids = profile.setdefault("solved_ids", [])
            if problem_id not in solved_ids:
                solved_ids.append(problem_id)
                solved_ids.sort()
    if outcome == "revealed":
        e["revealed"] = int(e.get("revealed", 0)) + 1
        e["level"] = min(int(e.get("level", 0)), 2)  # reveal caps mastery until a transfer check succeeds
        e["reveal_capped"] = True
    elif outcome == "solved" and hint_level == 0 and explained_back:
        if e.get("reveal_capped"):
            if transfer_passed:
                e["reveal_capped"] = False
                e["level"] = min(5, int(e.get("level", 0)) + 1)
            else:
                e["level"] = min(2, int(e.get("level", 0)))
        else:
            e["level"] = min(5, int(e.get("level", 0)) + 1)  # no level-up on "got it" alone
    schedule(e, quality(outcome, hint_level), today)
    e["updated_at"] = lm.utc_now()
    log = profile.setdefault("attempts_log", [])
    log.append({"date": today.isoformat(), "pattern": slug, "outcome": outcome, "hint_level": hint_level, "problem": lm.sanitize_single_line(problem) if problem else None})
    _cap(log)
    if predicted is not None and actual is not None:
        p, a = lm.sanitize_single_line(predicted).lower().replace(" ", ""), lm.sanitize_single_line(actual).lower().replace(" ", "")
        if not p or not a:
            raise ValueError("--predicted and --actual cannot be blank")
        cal = profile.setdefault("calibration", [])
        cal.append({"date": today.isoformat(), "predicted": p, "actual": a, "match": p == a})
        _cap(cal)
    return {"pattern": slug, "entry": e}


def due(profile: dict[str, Any], today: date | None = None) -> list[dict[str, Any]]:
    today = today or date.today()
    rows = []
    for slug, e in profile["patterns"].items():
        nr = e.get("next_review")
        if nr and date.fromisoformat(nr) <= today:
            rows.append({"pattern": slug, "next_review": nr, "days_overdue": (today - date.fromisoformat(nr)).days, "level": e.get("level", 0)})
    return sorted(rows, key=lambda r: (-r["days_overdue"], r["level"], r["pattern"]))


def log_mistake(profile: dict[str, Any], pattern: str, cause: str, note: str, confirmed: bool, today: date | None = None) -> dict[str, Any]:
    if not confirmed:
        raise ValueError("The learner must confirm the cause before it is logged (pass --confirmed).")
    if cause not in CAUSES:
        raise ValueError(f"cause must be one of {CAUSES}")
    item = {"date": (today or date.today()).isoformat(), "pattern": lm.normalize_slug(pattern), "cause": cause, "note": lm.sanitize_single_line(note)}
    log = profile.setdefault("mistakes", [])
    log.append(item)
    _cap(log)
    return item


def stats(profile: dict[str, Any], today: date | None = None) -> dict[str, Any]:
    all_attempts = profile.get("attempts_log", [])
    solved = [a for a in all_attempts if a.get("outcome") == "solved"][-10:]
    recent = all_attempts[-10:]
    indep = round(sum(1 - int(a.get("hint_level", 0)) / 4 for a in solved) / len(solved) * 100) if solved else None
    overall_indep = (
        round(sum((1 - int(a.get("hint_level", 0)) / 4) if a.get("outcome") == "solved" else 0 for a in recent) / len(recent) * 100)
        if recent
        else None
    )
    cal = profile.get("calibration", [])
    causes: dict[str, int] = {}
    for m in profile.get("mistakes", []):
        c = m.get("cause")
        if c:
            causes[c] = causes.get(c, 0) + 1
    return {"independence_score": indep, "overall_independence_score": overall_indep, "solves_counted": len(solved),
            "calibration_accuracy": round(sum(1 for c in cal if c.get("match")) / len(cal) * 100) if cal else None,
            "reveals": sum(int(e.get("revealed", 0)) for e in profile["patterns"].values()),
            "due_now": len(due(profile, today)), "top_mistake_causes": dict(sorted(causes.items(), key=lambda kv: -kv[1])[:3])}


def export_anki(profile: dict[str, Any], graph: dict[str, Any]) -> str:
    rows = []
    for slug in sorted(profile["patterns"]):
        g = graph["patterns"].get(slug)
        if g:
            rows.append(f"When do you reach for {g['name']}?\t{g['signal']}. Invariant: {g['invariant']}. Pitfall: {g['pitfall']}.")
    return "\n".join(rows) + ("\n" if rows else "")


def export_report(profile: dict[str, Any], today: date | None = None) -> str:
    s = stats(profile, today)
    lines = ["# Weekly progress", "", f"- Independence score: {s['independence_score'] if s['independence_score'] is not None else 'n/a'}",
             f"- Complexity-prediction accuracy: {s['calibration_accuracy'] if s['calibration_accuracy'] is not None else 'n/a'}",
             f"- Reveals used: {s['reveals']}", f"- Reviews due now: {s['due_now']}", "", "## Patterns", ""]
    for slug, e in sorted(profile["patterns"].items()):
        lines.append(f"- {slug}: level {e.get('level', 0)}, next review {e.get('next_review', 'not scheduled')}")
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p: argparse.ArgumentParser) -> argparse.ArgumentParser:
        p.add_argument("--file", type=Path, default=lm.DEFAULT_FILE)
        p.add_argument("--today", help="ISO date override (tests)")
        return p

    p = common(sub.add_parser("record-attempt")); p.add_argument("--pattern", required=True); p.add_argument("--outcome", choices=OUTCOMES, required=True)
    p.add_argument("--hint-level", type=int, default=0); p.add_argument("--explained-back", action="store_true")
    p.add_argument("--transfer-passed", action="store_true"); p.add_argument("--problem-id", type=int)
    p.add_argument("--predicted"); p.add_argument("--actual"); p.add_argument("--problem")
    common(sub.add_parser("due"))
    common(sub.add_parser("stats"))
    p = common(sub.add_parser("log-mistake")); p.add_argument("--pattern", required=True); p.add_argument("--cause", choices=CAUSES, required=True)
    p.add_argument("--note", default=""); p.add_argument("--confirmed", action="store_true")
    common(sub.add_parser("export-anki")).add_argument("--out", type=Path)
    common(sub.add_parser("export-report")).add_argument("--out", type=Path)
    p = common(sub.add_parser("forget")); p.add_argument("--yes", action="store_true")
    p = common(sub.add_parser("set-policy")); p.add_argument("--code-reveal", choices=CODE_REVEAL, required=True)
    return ap


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        today = date.fromisoformat(args.today) if getattr(args, "today", None) else None
        if args.cmd == "forget":
            if not args.yes:
                raise ValueError("forget deletes all learner memory; re-run with --yes")
            lm.validate_path(args.file)
            n = 0
            for f in [args.file, *args.file.parent.glob(glob.escape(args.file.name) + ".bak-*")]:
                if (f.is_file() or f.is_symlink()) and not f.is_dir():
                    f.unlink(); n += 1
            print(json.dumps({"deleted_files": n})); return 0
        profile = lm.load_profile(args.file, create_if_missing=True)
        if args.cmd == "record-attempt":
            out = record_attempt(profile, args.pattern, args.outcome, args.hint_level, args.explained_back, args.predicted, args.actual, args.problem, today, args.transfer_passed, args.problem_id)
            lm.save_profile(args.file, profile); print(json.dumps(out, indent=2)); return 0
        if args.cmd == "set-policy":
            pol = profile.get("policy")
            if not isinstance(pol, dict):
                pol = {}
                profile["policy"] = pol
            pol["code_reveal"] = args.code_reveal
            lm.save_profile(args.file, profile); print(json.dumps(profile["policy"])); return 0
        if args.cmd == "due":
            print(json.dumps(due(profile, today), indent=2)); return 0
        if args.cmd == "stats":
            print(json.dumps(stats(profile, today), indent=2)); return 0
        if args.cmd == "log-mistake":
            out = log_mistake(profile, args.pattern, args.cause, args.note, args.confirmed, today)
            lm.save_profile(args.file, profile); print(json.dumps(out, indent=2)); return 0
        if args.cmd in ("export-anki", "export-report"):
            if args.cmd == "export-anki":
                graph = json.loads((Path(__file__).resolve().parent.parent / "data" / "pattern-graph.json").read_text(encoding="utf-8"))
                text = export_anki(profile, graph)
            else:
                text = export_report(profile, today)
            if args.out:
                lm.validate_path(args.out)
                args.out.parent.mkdir(parents=True, exist_ok=True)
                with args.out.open("w", encoding="utf-8", newline="\n") as fh:
                    fh.write(text)
                print(json.dumps({"wrote": str(args.out)}))
            else:
                print(text, end="")
            return 0
    except (ValueError, FileNotFoundError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr); return 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

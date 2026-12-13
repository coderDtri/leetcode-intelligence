#!/usr/bin/env python3
"""Zero-dependency local learner pattern & cognitive-style memory CLI."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_FILE = Path(".leetcode-intelligence/learner-memory.json")
VALID_DEPTHS = ("surface", "procedural", "deep", "intuitive")
VALID_EASES = ("easy", "moderate", "hard")
VALID_MODALITIES = (
    "notepad_steps",
    "flowcharts",
    "state_tables",
    "dry_run_tables",
    "ds_diagrams",
    "animations",
    "youtube_walkthroughs",
    "analogy_first",
    "formal_proof",
)

# Bridge map: target_pattern -> list of (anchor_pattern, invariant_shift_hint)
PATTERN_BRIDGES: dict[str, list[tuple[str, str]]] = {
    "prefix-sum-hashmap": [
        (
            "frequency-hashmap",
            "Same complement lookup as Two Sum (`seen[target - x]`), shifting keys from raw values to running prefix sums plus `{0: 1}` empty-prefix initialization.",
        ),
        (
            "sliding-window",
            "Handles negative numbers where monotonic shrinking fails by replacing `[l..r]` tracking with invertible prefix differences.",
        ),
    ],
    "sliding-window": [
        (
            "two-pointers",
            "Same monotonic left/right pointer movement, maintaining an aggregate invariant across the full span `[l..r]` instead of comparing endpoints.",
        ),
        (
            "frequency-hashmap",
            "Combines your frequency-map validity check with two monotonic boundary pointers.",
        ),
    ],
    "monotonic-deque": [
        (
            "sliding-window",
            "Same `[l..r]` window boundaries, adding a deque that evicts dominated candidates so extrema stay O(1).",
        ),
        (
            "monotonic-stack",
            "Same domination-eviction invariant as a monotonic stack, plus front eviction when indices leave `[l..r]`.",
        ),
    ],
    "binary-search-on-answer": [
        (
            "binary-search",
            "Same monotonic halving of `[lo..hi]`, replacing direct `nums[mid]` comparison with a monotonic feasibility test `ok(mid)`.",
        ),
        (
            "two-pointers",
            "Exploits ordered monotonicity over the answer space rather than an input array.",
        ),
    ],
    "dp-1d": [
        (
            "backtracking",
            "Same choice tree, caching overlapping `(index)` subproblems into a 1D table so repeated states run once.",
        ),
        (
            "tree-dfs",
            "Same bottom-up subproblem aggregation, turning recursive return values into sequential state transitions.",
        ),
    ],
    "dp-2d": [
        (
            "dp-1d",
            "Adds a second state axis (e.g., second string index or remaining capacity), filling cell `(i, j)` from `(i-1, j)`, `(i, j-1)`, or `(i-1, j-1)`.",
        ),
    ],
    "dijkstra": [
        (
            "bfs",
            "Same shortest-frontier expansion from source, swapping the unweighted FIFO queue for a min-heap plus stale-pop guard (`d > dist[u]`).",
        ),
    ],
    "topological-sort": [
        (
            "bfs",
            "Same multi-source BFS queue expansion, starting from `indegree == 0` nodes and decrementing downstream dependencies.",
        ),
    ],
}

PATTERN_DEFAULT_MODALITIES: dict[str, list[str]] = {
    "dp-1d": ["state_tables", "notepad_steps", "ds_diagrams"],
    "dp-2d": ["state_tables", "ds_diagrams", "dry_run_tables"],
    "sliding-window": ["ds_diagrams", "dry_run_tables", "flowcharts"],
    "two-pointers": ["ds_diagrams", "dry_run_tables", "notepad_steps"],
    "prefix-sum-hashmap": ["dry_run_tables", "ds_diagrams", "notepad_steps"],
    "binary-search-on-answer": ["flowcharts", "dry_run_tables", "notepad_steps"],
    "bfs": ["ds_diagrams", "flowcharts", "animations"],
    "dijkstra": ["ds_diagrams", "dry_run_tables", "flowcharts"],
    "monotonic-stack": ["ds_diagrams", "dry_run_tables", "notepad_steps"],
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_slug(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    if not cleaned:
        raise ValueError(f"Invalid pattern identifier: {value!r}")
    return cleaned


def normalize_modality(value: str, strict: bool = True) -> str:
    norm = re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")
    if not norm:
        raise ValueError(f"Invalid empty learning modality: {value!r}")
    if strict and norm not in VALID_MODALITIES:
        raise ValueError(f"Unknown modality {norm!r}; valid options: {', '.join(VALID_MODALITIES)}")
    return norm


def sanitize_single_line(value: Any, max_len: int = 240) -> str:
    return re.sub(r"[\r\n\x00]+", " ", str(value)).strip()[:max_len]


def validate_path(path: Path) -> Path:
    if "\x00" in str(path):
        raise ValueError("Path contains null byte")
    if not path.name or path.name in {".", ".."}:
        raise ValueError(f"Path must point to a JSON file, not a directory: {path}")
    if path.is_symlink():
        raise ValueError(f"Refusing symlink path: {path}")
    return path


def default_profile() -> dict[str, Any]:
    return {
        "schema_version": "4.0.0",
        "updated_at": utc_now(),
        "preferred_language": "unknown",
        "learning_modalities": ["notepad_steps", "flowcharts", "dry_run_tables", "ds_diagrams"],
        "notes": [],
        "patterns": {},
        "attempts_log": [],
        "calibration": [],
        "mistakes": [],
        "policy": {"code_reveal": "never"},
        "solved_ids": [],
    }


def _validate_pattern_entry(name: str, meta: Any) -> dict[str, Any]:
    if not isinstance(meta, dict):
        raise ValueError(f"Pattern entry {name!r} must be a JSON object")
    lvl = meta.get("level", 0)
    if isinstance(lvl, bool) or not isinstance(lvl, int) or not (0 <= lvl <= 5):
        raise ValueError(f"Pattern {name!r} has invalid 'level': {lvl!r}")
    depth = str(meta.get("depth", "surface"))
    if depth not in VALID_DEPTHS:
        raise ValueError(f"Pattern {name!r} has invalid 'depth': {depth!r}")
    ease = str(meta.get("ease", "moderate"))
    if ease not in VALID_EASES:
        raise ValueError(f"Pattern {name!r} has invalid 'ease': {ease!r}")
    anchors = meta.get("anchors", [])
    pitfalls = meta.get("pitfalls", [])
    if not isinstance(anchors, list) or not isinstance(pitfalls, list):
        raise ValueError(f"Pattern {name!r} anchors/pitfalls must be lists")
    out: dict[str, Any] = {
        "level": lvl,
        "depth": depth,
        "ease": ease,
        "anchors": [c for a in anchors if (c := sanitize_single_line(a))],
        "pitfalls": [c for p in pitfalls if (c := sanitize_single_line(p))],
        "updated_at": str(meta.get("updated_at") or utc_now()),
    }
    for key in ("attempts", "solves", "revealed", "streak", "interval_days"):
        if key in meta:
            v = meta[key]
            if isinstance(v, bool) or not isinstance(v, int) or v < 0:
                raise ValueError(f"Pattern {name!r} has invalid {key!r}: {v!r}")
            out[key] = v
    if "ease_factor" in meta:
        ef = meta["ease_factor"]
        if isinstance(ef, bool) or not isinstance(ef, (int, float)) or not 1.3 <= ef <= 3.5:
            raise ValueError(f"Pattern {name!r} has invalid 'ease_factor': {ef!r}")
        out["ease_factor"] = float(ef)
    for key in ("last_seen", "next_review"):
        if meta.get(key) is not None:
            val = str(meta[key])
            try:
                date.fromisoformat(val)
            except ValueError as exc:
                raise ValueError(f"Pattern {name!r} has invalid {key!r}: {val!r}") from exc
            out[key] = val
    if "reveal_capped" in meta:
        if not isinstance(meta["reveal_capped"], bool):
            raise ValueError(f"Pattern {name!r} has invalid 'reveal_capped': {meta['reveal_capped']!r}")
        out["reveal_capped"] = meta["reveal_capped"]
    return out


ALLOWED_PROFILE_KEYS = frozenset(default_profile().keys())


def load_profile(path: Path, create_if_missing: bool = False) -> dict[str, Any]:
    validate_path(path)
    if not path.exists():
        if not create_if_missing:
            raise FileNotFoundError(f"Learner memory file not found: {path}")
        return default_profile()
    if path.is_dir():
        raise ValueError(f"Learner memory path is a directory, not a file: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Corrupt learner memory JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Learner memory root must be a JSON object in {path}")
    profile = default_profile()
    for key in ALLOWED_PROFILE_KEYS:
        if key in data:
            profile[key] = data[key]
    old_version = str(data.get("schema_version", "")) or None
    current_version = default_profile()["schema_version"]
    if old_version is not None and old_version != current_version:
        profile["_migrated_from"] = old_version
    profile["schema_version"] = current_version
    for key in ("attempts_log", "calibration", "mistakes"):
        if not isinstance(profile.get(key), list) or any(not isinstance(item, dict) for item in profile[key]):
            raise ValueError(f"'{key}' must be a list of objects in {path}")
    raw_patterns = profile.get("patterns")
    if not isinstance(raw_patterns, dict):
        raise ValueError(f"'patterns' must be a JSON object in {path}")
    profile["patterns"] = {str(k): _validate_pattern_entry(str(k), v) for k, v in raw_patterns.items()}
    if not isinstance(profile.get("learning_modalities"), list):
        raise ValueError(f"'learning_modalities' must be a list in {path}")
    profile["learning_modalities"] = [normalize_modality(str(m), strict=True) for m in profile["learning_modalities"]]
    if not isinstance(profile.get("notes"), list):
        raise ValueError(f"'notes' must be a list in {path}")
    profile["notes"] = [c for n in profile["notes"][:20] if (c := sanitize_single_line(n))]
    if not isinstance(profile.get("policy"), dict):
        raise ValueError(f"'policy' must be a JSON object in {path}")
    cr = profile["policy"].get("code_reveal", "never")
    if cr not in ("never", "after_solve"):
        raise ValueError(f"Invalid policy.code_reveal {cr!r} in {path}")
    profile["policy"] = {"code_reveal": cr}
    if not isinstance(profile.get("solved_ids"), list) or any(isinstance(i, bool) or not isinstance(i, int) or i <= 0 for i in profile["solved_ids"]):
        raise ValueError(f"'solved_ids' must be a list of positive integers in {path}")
    profile["preferred_language"] = sanitize_single_line(profile.get("preferred_language", "unknown"), max_len=32).lower() or "unknown"
    return profile


def save_profile(path: Path, profile: dict[str, Any]) -> None:
    validate_path(path)
    profile["updated_at"] = utc_now()
    path.parent.mkdir(parents=True, exist_ok=True)
    migrated_from = profile.pop("_migrated_from", None)
    if migrated_from and path.exists():
        safe_ver = re.sub(r"[^A-Za-z0-9._-]", "_", str(migrated_from))
        backup = path.with_name(path.name + f".bak-v{safe_ver}")
        if not backup.exists() and not backup.is_symlink():
            backup.write_bytes(path.read_bytes())
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.stem}_", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(profile, indent=2, sort_keys=False) + "\n")
        tmp_path.replace(path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def _is_strong_entry(meta: dict[str, Any]) -> bool:
    level = int(meta.get("level", 0))
    depth = str(meta.get("depth", "surface"))
    ease = str(meta.get("ease", "moderate"))
    return ease != "hard" and (level >= 4 or depth in {"deep", "intuitive"} or ease == "easy")


def strong_patterns(profile: dict[str, Any]) -> list[str]:
    return [
        name
        for name, meta in sorted(profile.get("patterns", {}).items())
        if isinstance(meta, dict) and _is_strong_entry(meta)
    ]


def weak_patterns(profile: dict[str, Any]) -> list[str]:
    strong = set(strong_patterns(profile))
    result: list[str] = []
    for name, meta in sorted(profile.get("patterns", {}).items()):
        if not isinstance(meta, dict) or name in strong:
            continue
        level = int(meta.get("level", 0))
        ease = str(meta.get("ease", "moderate"))
        depth = str(meta.get("depth", "surface"))
        if ease == "hard" or (level <= 2 and depth in {"surface", "procedural"}):
            result.append(name)
    return result


def recommend_for_target(profile: dict[str, Any], target_pattern: str) -> dict[str, Any]:
    slug = normalize_slug(target_pattern)
    patterns: dict[str, Any] = profile.get("patterns", {})
    strong = set(strong_patterns(profile))

    bridges: list[dict[str, str]] = []
    for anchor, shift in PATTERN_BRIDGES.get(slug, []):
        if anchor in strong:
            anchor_meta = patterns.get(anchor, {})
            bridges.append(
                {
                    "from_pattern": anchor,
                    "anchor_ease": str(anchor_meta.get("ease", "unknown")),
                    "anchor_depth": str(anchor_meta.get("depth", "unknown")),
                    "bridge_explanation": shift,
                }
            )

    user_styles = list(profile.get("learning_modalities", []))
    pattern_styles = PATTERN_DEFAULT_MODALITIES.get(slug, ["notepad_steps", "flowcharts", "dry_run_tables"])
    prioritized_styles: list[str] = []
    for style in user_styles + pattern_styles:
        if style not in prioritized_styles:
            prioritized_styles.append(style)

    existing = patterns.get(slug, {})
    return {
        "target_pattern": slug,
        "preferred_language": profile.get("preferred_language", "unknown"),
        "existing_status": existing if existing else None,
        "bridge_from": bridges,
        "recommended_modalities": prioritized_styles[:4],
        "known_pitfalls": existing.get("pitfalls", []) if isinstance(existing, dict) else [],
        "existing_anchors": existing.get("anchors", []) if isinstance(existing, dict) else [],
    }


def export_state_block(profile: dict[str, Any], problem: str = "none", pattern: str = "none", hint_level: int = 0) -> str:
    if isinstance(hint_level, bool) or not (0 <= hint_level <= 4):
        raise ValueError("--hint-level must be between 0 and 4")
    patterns = profile.get("patterns", {})
    levels = ", ".join(
        f"{k}:{v.get('level', 0)}/{v.get('depth', 'surface')}"
        for k, v in sorted(patterns.items())
        if isinstance(v, dict)
    ) or "none"
    strong = ", ".join(strong_patterns(profile)) or "none"
    weak = ", ".join(weak_patterns(profile)) or "none"
    styles = ", ".join(sanitize_single_line(m) for m in profile.get("learning_modalities", [])) or "none"

    pitfalls: list[str] = []
    anchors: list[str] = []
    for name, meta in sorted(patterns.items()):
        if isinstance(meta, dict):
            for pit in meta.get("pitfalls", []):
                clean_pit = sanitize_single_line(pit).replace(";", ",").replace("=", ":")
                pitfalls.append(f"{name}={clean_pit}")
            for anc in meta.get("anchors", []):
                clean_anc = sanitize_single_line(anc).replace(";", ",").replace("=", ":")
                anchors.append(f"{name}={clean_anc}")

    lines = [
        "LEETCODE_INTELLIGENCE_STATE",
        f"problem: {sanitize_single_line(problem)}",
        f"language: {sanitize_single_line(profile.get('preferred_language', 'unknown'))}",
        f"pattern: {sanitize_single_line(pattern)}",
        f"hint_level: {hint_level}",
        f"learning_style: {styles}",
        f"strong_patterns: {strong}",
        f"weak_patterns: {weak}",
        f"pattern_levels: {levels}",
        f"anchors: {'; '.join(anchors[:5]) if anchors else 'none'}",
        "progress: restored from learner profile",
        f"gaps: {'; '.join(pitfalls[:5]) if pitfalls else 'none'}",
    ]
    return "\n".join(lines)


def import_state_block(profile: dict[str, Any], block_text: str) -> dict[str, Any]:
    fields: dict[str, str] = {}
    for raw_line in block_text.splitlines():
        line = raw_line.strip()
        if not line or line == "LEETCODE_INTELLIGENCE_STATE" or ":" not in line:
            continue
        key, val = line.split(":", 1)
        fields[key.strip().lower()] = val.strip()

    lang = sanitize_single_line(fields.get("language", ""), max_len=32).lower()
    if lang and lang != "unknown" and re.fullmatch(r"[a-z0-9_+.#-]{1,24}", lang):
        profile["preferred_language"] = lang

    styles_raw = fields.get("learning_style", "")
    if styles_raw and styles_raw.lower() != "none":
        parsed_styles: list[str] = []
        for item in styles_raw.split(","):
            if item.strip():
                s = normalize_modality(item, strict=True)
                if s not in parsed_styles:
                    parsed_styles.append(s)
        if parsed_styles:
            profile["learning_modalities"] = parsed_styles

    patterns = profile.setdefault("patterns", {})
    now = utc_now()

    strong_raw = fields.get("strong_patterns", "")
    if strong_raw and strong_raw.lower() != "none":
        for item in strong_raw.split(","):
            if item.strip():
                slug = normalize_slug(item)
                entry = patterns.setdefault(
                    slug,
                    {"level": 4, "depth": "deep", "ease": "easy", "anchors": [], "pitfalls": [], "updated_at": now},
                )
                entry["depth"] = "intuitive" if entry.get("depth") == "intuitive" else "deep"
                entry["ease"] = "easy"
                entry["level"] = max(4, int(entry.get("level", 4)))
                entry["updated_at"] = now

    weak_raw = fields.get("weak_patterns", "")
    if weak_raw and weak_raw.lower() != "none":
        for item in weak_raw.split(","):
            if item.strip():
                slug = normalize_slug(item)
                entry = patterns.setdefault(
                    slug,
                    {"level": 1, "depth": "surface", "ease": "hard", "anchors": [], "pitfalls": [], "updated_at": now},
                )
                entry["ease"] = "hard"
                if int(entry.get("level", 1)) >= 4:
                    entry["level"] = 2
                if entry.get("depth") in {"deep", "intuitive"}:
                    entry["depth"] = "procedural"
                entry["updated_at"] = now

    levels_raw = fields.get("pattern_levels", "")
    if levels_raw and levels_raw.lower() != "none":
        for pair in levels_raw.split(","):
            if ":" not in pair:
                continue
            pname, pval = pair.rsplit(":", 1)
            slug = normalize_slug(pname)
            depth_override: str | None = None
            if "/" in pval:
                lvl_str, depth_cand = pval.split("/", 1)
                if depth_cand.strip() in VALID_DEPTHS:
                    depth_override = depth_cand.strip()
            else:
                lvl_str = pval
            try:
                lvl = max(0, min(5, int(lvl_str.strip())))
            except ValueError:
                continue
            entry = patterns.setdefault(
                slug,
                {"level": lvl, "depth": "procedural", "ease": "moderate", "anchors": [], "pitfalls": [], "updated_at": now},
            )
            entry["level"] = lvl
            if depth_override:
                entry["depth"] = depth_override
            entry["updated_at"] = now

    for field_name, target_key in (("anchors", "anchors"), ("gaps", "pitfalls")):
        raw_items = fields.get(field_name, "")
        if raw_items and raw_items.lower() != "none":
            for chunk in raw_items.split(";"):
                if "=" in chunk:
                    pname, txt = chunk.split("=", 1)
                    slug = normalize_slug(pname)
                    entry = patterns.setdefault(
                        slug,
                        {"level": 0, "depth": "surface", "ease": "moderate", "anchors": [], "pitfalls": [], "updated_at": now},
                    )
                    cleaned = sanitize_single_line(txt)
                    if cleaned and cleaned not in entry.setdefault(target_key, []):
                        entry[target_key].append(cleaned)
                    entry["updated_at"] = now

    return profile


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage local LeetCode Intelligence learner cognitive & pattern memory.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a new learner memory JSON file if missing.")
    p_init.add_argument("--file", type=Path, default=DEFAULT_FILE)

    p_show = sub.add_parser("show", help="Display learner memory profile.")
    p_show.add_argument("--file", type=Path, default=DEFAULT_FILE)

    p_prefs = sub.add_parser("set-prefs", help="Update preferred language, learning styles, or notes.")
    p_prefs.add_argument("--file", type=Path, default=DEFAULT_FILE)
    p_prefs.add_argument("--language", help="Preferred language, e.g. python, cpp, java, js, rust, go, csharp")
    p_prefs.add_argument("--styles", nargs="+", help=f"Replace ordered learning modalities ({', '.join(VALID_MODALITIES)})")
    p_prefs.add_argument("--add-style", help="Prepend/add a preferred learning modality")
    p_prefs.add_argument("--remove-style", help="Remove a learning modality")
    p_prefs.add_argument("--note", help="Append a concise learning-preference note")

    p_pat = sub.add_parser("record-pattern", help="Record pattern comprehension depth, ease, level, anchor, or pitfall.")
    p_pat.add_argument("--file", type=Path, default=DEFAULT_FILE)
    p_pat.add_argument("--pattern", required=True, help="Pattern name (normalized to slug)")
    p_pat.add_argument("--level", type=int, help="Mastery level 0..5")
    p_pat.add_argument("--depth", choices=VALID_DEPTHS, help="Comprehension depth")
    p_pat.add_argument("--ease", choices=VALID_EASES, help="How easily the learner grasps it")
    p_pat.add_argument("--anchor", help="Mental anchor or explanation that clicked")
    p_pat.add_argument("--pitfall", help="Recurring mistake to pre-empt")

    p_rec = sub.add_parser("recommend", help="Get bridge patterns and preferred modalities for a target pattern.")
    p_rec.add_argument("--file", type=Path, default=DEFAULT_FILE)
    p_rec.add_argument("--target-pattern", required=True)

    p_exp = sub.add_parser("export-state", help="Export compact LEETCODE_INTELLIGENCE_STATE block.")
    p_exp.add_argument("--file", type=Path, default=DEFAULT_FILE)
    p_exp.add_argument("--problem", default="none")
    p_exp.add_argument("--pattern", default="none")
    p_exp.add_argument("--hint-level", type=int, default=0)

    p_imp = sub.add_parser("import-state", help="Import a LEETCODE_INTELLIGENCE_STATE block into JSON memory.")
    p_imp.add_argument("--file", type=Path, default=DEFAULT_FILE)
    grp = p_imp.add_mutually_exclusive_group(required=True)
    grp.add_argument("--state-file", type=Path)
    grp.add_argument("--text")

    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "init":
            profile = load_profile(args.file, create_if_missing=True)
            save_profile(args.file, profile)
            print(json.dumps(profile, indent=2))
            return 0

        if args.command == "show":
            profile = load_profile(args.file, create_if_missing=False)
            print(json.dumps(profile, indent=2))
            return 0

        if args.command == "set-prefs":
            profile = load_profile(args.file, create_if_missing=True)
            if args.language is not None:
                lang = sanitize_single_line(args.language, max_len=32).lower()
                if not lang or not re.fullmatch(r"[a-z0-9_+.#-]{1,24}", lang):
                    raise ValueError(f"Invalid --language value: {args.language!r}")
                profile["preferred_language"] = lang
            if args.styles is not None:
                cleaned: list[str] = []
                for s in args.styles:
                    norm = normalize_modality(s, strict=True)
                    if norm not in cleaned:
                        cleaned.append(norm)
                profile["learning_modalities"] = cleaned
            if args.add_style is not None:
                norm = normalize_modality(args.add_style, strict=True)
                mods = [m for m in profile["learning_modalities"] if m != norm]
                mods.insert(0, norm)
                profile["learning_modalities"] = mods
            if args.remove_style is not None:
                norm = normalize_modality(args.remove_style, strict=False)
                profile["learning_modalities"] = [m for m in profile["learning_modalities"] if m != norm]
            if args.note is not None:
                note = sanitize_single_line(args.note)
                if note and note not in profile["notes"]:
                    profile["notes"].append(note)
            save_profile(args.file, profile)
            print(json.dumps(profile, indent=2))
            return 0

        if args.command == "record-pattern":
            profile = load_profile(args.file, create_if_missing=True)
            slug = normalize_slug(args.pattern)
            entry = profile["patterns"].setdefault(
                slug,
                {
                    "level": 0,
                    "depth": "surface",
                    "ease": "moderate",
                    "anchors": [],
                    "pitfalls": [],
                    "updated_at": utc_now(),
                },
            )
            if args.level is not None:
                if not 0 <= args.level <= 5:
                    raise ValueError("--level must be between 0 and 5")
                entry["level"] = args.level
            if args.depth:
                entry["depth"] = args.depth
            if args.ease:
                entry["ease"] = args.ease
            if args.anchor is not None:
                anc = sanitize_single_line(args.anchor)
                if anc and anc not in entry.setdefault("anchors", []):
                    entry["anchors"].append(anc)
            if args.pitfall is not None:
                pit = sanitize_single_line(args.pitfall)
                if pit and pit not in entry.setdefault("pitfalls", []):
                    entry["pitfalls"].append(pit)
            entry["updated_at"] = utc_now()
            save_profile(args.file, profile)
            print(json.dumps({"pattern": slug, "entry": entry}, indent=2))
            return 0

        if args.command == "recommend":
            profile = load_profile(args.file, create_if_missing=True)
            rec = recommend_for_target(profile, args.target_pattern)
            print(json.dumps(rec, indent=2))
            return 0

        if args.command == "export-state":
            profile = load_profile(args.file, create_if_missing=False)
            print(export_state_block(profile, args.problem, args.pattern, args.hint_level))
            return 0

        if args.command == "import-state":
            profile = load_profile(args.file, create_if_missing=True)
            if args.state_file:
                validate_path(args.state_file)
                text = args.state_file.read_text(encoding="utf-8")
            else:
                text = str(args.text)
            updated = import_state_block(profile, text)
            save_profile(args.file, updated)
            print(json.dumps(updated, indent=2))
            return 0

    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())

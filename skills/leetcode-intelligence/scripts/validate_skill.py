#!/usr/bin/env python3
"""Deterministic, read-only-safe validator for the leetcode-intelligence skill and plugin package."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILL_MD = SKILL_DIR / "SKILL.md"
ALLOWED_FRONTMATTER_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
BANNED_HOST_TOKENS = (
    "${CLAUDE_SESSION_ID}",
    "${CLAUDE_SKILL_DIR}",
    "${CLAUDE_PLUGIN_ROOT}",
    "${CLAUDE_PROJECT_DIR}",
    "$ARGUMENTS",
)
EXPECTED_MANIFESTS = (
    ".codex-plugin/plugin.json",
    ".claude-plugin/plugin.json",
    ".agent-plugin/plugin.json",
    ".antigravity-plugin/plugin.json",
)


def _strip_outer_quotes(val: str) -> str:
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
        return val[1:-1]
    return val


def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    clean = text.lstrip("\ufeff").replace("\r\n", "\n")
    if not re.match(r"^---[ \t]*\n", clean):
        raise ValueError("SKILL.md must start with YAML frontmatter '---'")
    parts = re.split(r"^---[ \t]*$", clean, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        raise ValueError("SKILL.md missing closing '---' frontmatter delimiter")
    raw_yaml, body = parts[1], parts[2]
    data: dict[str, object] = {}
    lines = raw_yaml.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            raise ValueError(f"Invalid YAML frontmatter line: {line!r}")
        key, val = m.group(1), m.group(2).strip()
        if val in {">-", "|", ">", "|-"}:
            block: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                if lines[i].strip():
                    block.append(lines[i].strip())
                i += 1
            joiner = "\n" if val.startswith("|") else " "
            data[key] = joiner.join(block)
            continue
        if val == "":
            nested: dict[str, str] = {}
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                stripped = lines[i].strip()
                if stripped and not stripped.startswith("#"):
                    nm = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", stripped)
                    if not nm:
                        raise ValueError(f"Invalid nested YAML line: {lines[i]!r}")
                    nested[nm.group(1)] = _strip_outer_quotes(nm.group(2).strip())
                i += 1
            data[key] = nested
            continue
        data[key] = _strip_outer_quotes(val)
        i += 1
    return data, body


def extract_fenced_blocks(text: str) -> list[str]:
    """Extract top-level fenced code blocks (supporting 3+ backtick outer fences)."""
    blocks: list[str] = []
    lines = text.replace("\r\n", "\n").splitlines(keepends=True)
    in_fence = False
    fence_len = 0
    buf: list[str] = []
    for line in lines:
        stripped = line.rstrip("\n")
        if not in_fence:
            m = re.match(r"^(`{3,})([a-zA-Z0-9_-]*)\s*$", stripped)
            if m:
                in_fence = True
                fence_len = len(m.group(1))
                buf = []
        else:
            if re.fullmatch(rf"`{{{fence_len},}}\s*", stripped):
                blocks.append("".join(buf))
                in_fence = False
                fence_len = 0
            else:
                buf.append(line)
    return blocks


def extract_section_block(text: str, heading_prefix: str, next_heading_prefix: str | None = None) -> str | None:
    normalized = text.replace("\r\n", "\n")
    start_m = re.search(rf"^##\s+{re.escape(heading_prefix)}[^\n]*\n", normalized, flags=re.MULTILINE)
    if not start_m:
        return None
    tail = normalized[start_m.end():]
    if next_heading_prefix:
        end_m = re.search(rf"^##\s+{re.escape(next_heading_prefix)}[^\n]*", tail, flags=re.MULTILINE)
        if end_m:
            tail = tail[:end_m.start()]
    blocks = extract_fenced_blocks(tail)
    return blocks[0].strip() if blocks else None


def _strip_fenced_blocks(text: str) -> str:
    """Strip 3+ backtick fenced blocks cleanly without leaving nested fences."""
    out: list[str] = []
    in_fence = False
    fence_len = 0
    for line in text.replace("\r\n", "\n").splitlines(keepends=True):
        stripped = line.rstrip("\n")
        if not in_fence:
            m = re.match(r"^(`{3,})([a-zA-Z0-9_-]*)\s*$", stripped)
            if m:
                in_fence = True
                fence_len = len(m.group(1))
                continue
            out.append(line)
        elif re.fullmatch(rf"`{{{fence_len},}}\s*", stripped):
            in_fence = False
            fence_len = 0
    return "".join(out)


def check_links(md_path: Path, errors: list[str], skill_root: Path = SKILL_DIR) -> set[Path]:
    text = md_path.read_text(encoding="utf-8")
    cleaned = _strip_fenced_blocks(text)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    linked_files: set[Path] = set()
    root_resolved = skill_root.resolve()
    try:
        disp = md_path.relative_to(skill_root)
    except ValueError:
        disp = md_path
    for raw_target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", cleaned):
        parts = raw_target.strip().split()
        if not parts:
            continue
        target = parts[0]
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        rel = target.split("#", 1)[0]
        if not rel:
            continue
        resolved = (md_path.parent / rel).resolve()
        if not resolved.is_relative_to(root_resolved):
            errors.append(f"{disp}: link escapes skill root -> {raw_target}")
        elif not resolved.exists():
            errors.append(f"{disp}: broken link -> {raw_target}")
        else:
            linked_files.add(resolved)
    return linked_files


def validate_evals(errors: list[str]) -> int:
    evals_path = SKILL_DIR / "tests" / "evals.json"
    if not evals_path.exists():
        errors.append("tests/evals.json missing")
        return 0
    try:
        payload = json.loads(evals_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"tests/evals.json invalid JSON: {exc}")
        return 0
    if not isinstance(payload, dict):
        errors.append("tests/evals.json root must be a JSON object")
        return 0
    evals = payload.get("evals")
    if not isinstance(evals, list) or not evals:
        errors.append("tests/evals.json must contain a non-empty 'evals' list")
        return 0
    seen_ids: set[str] = set()
    has_negative = False
    for idx, item in enumerate(evals):
        if not isinstance(item, dict):
            errors.append(f"tests/evals.json entry[{idx}] must be an object")
            continue
        eid = item.get("id")
        if not isinstance(eid, str) or not eid or eid in seen_ids:
            errors.append(f"tests/evals.json duplicate or invalid id: {eid!r}")
        else:
            seen_ids.add(eid)
        if not item.get("prompt") or not isinstance(item.get("assertions"), list) or not item["assertions"]:
            errors.append(f"tests/evals.json case {eid!r} missing prompt or assertions")
        if item.get("should_trigger") is False:
            has_negative = True
    if not has_negative:
        errors.append("tests/evals.json must include at least one negative trigger test (should_trigger: false)")
    return len(evals)


def check_plugin_manifests(skill_version: str | None, errors: list[str]) -> None:
    plugin_root = SKILL_DIR.parent.parent
    present = [rel for rel in EXPECTED_MANIFESTS if (plugin_root / rel).exists()]
    if not present:
        return
    if len(present) != len(EXPECTED_MANIFESTS):
        missing = sorted(set(EXPECTED_MANIFESTS) - set(present))
        errors.append(f"Missing expected plugin manifests in repo root: {missing}")
    for rel in present:
        manifest = plugin_root / rel
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON -> {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"{rel}: manifest must be a JSON object")
            continue
        if data.get("name") != SKILL_DIR.name:
            errors.append(f"{rel}: name {data.get('name')!r} != {SKILL_DIR.name!r}")
        if skill_version and data.get("version") != skill_version:
            errors.append(f"{rel}: version {data.get('version')!r} != SKILL.md version {skill_version!r}")
        if data.get("license") != "MIT":
            errors.append(f"{rel}: expected license 'MIT', got {data.get('license')!r}")
        if rel in {".codex-plugin/plugin.json", ".agent-plugin/plugin.json"} and data.get("skills") != "./skills/":
            errors.append(f"{rel}: expected skills='./skills/', got {data.get('skills')!r}")


# ---- v4 budget and consistency gates --------------------------------------------------------
MAX_SKILL_LINES = 120
MAX_SKILL_TOKENS = 1500
MAX_DESC_CHARS = 600
MAX_REF_LINES = 150
MAX_ROUTER_FILES = 2
MIN_EVAL_CASES = 150


def est_tokens(text: str) -> int:
    """Rough token estimate (words x 1.35); good enough for budget gating."""
    return round(len(text.split()) * 1.35)


def check_router(skill_text: str, errors: list[str]) -> dict[str, list[str]]:
    m_sec = re.search(r"^## 2\. Router.*?(?=^## 3\.)", skill_text.replace("\r\n", "\n"), re.M | re.S)
    sec = m_sec.group(0) if m_sec else None
    rows: dict[str, list[str]] = {}
    if not sec:
        errors.append("SKILL.md missing '## 2. Router' section")
        return rows
    for line in sec.splitlines():
        m = re.match(r"\|\s*\*\*(\w+)\*\*\s*\|", line)
        if not m:
            continue
        files = re.findall(r"`(references/[\w\-./]+\.md)`", line)
        rows[m.group(1)] = files
        if len(files) > MAX_ROUTER_FILES:
            errors.append(f"router mode {m.group(1)!r} loads {len(files)} files (max {MAX_ROUTER_FILES})")
        for f in files:
            if not (SKILL_DIR / f).exists():
                errors.append(f"router mode {m.group(1)!r} references missing {f}")
    try:
        sys.path.insert(0, str(SKILL_DIR / "scripts"))
        import eval_runner  # noqa: PLC0415

        if {k: v for k, v in eval_runner.MODE_FILES.items()} != rows:
            errors.append("eval_runner.MODE_FILES does not match the SKILL.md router table")
    except ImportError:
        errors.append("scripts/eval_runner.py not importable")
    return rows


def check_budgets(skill_text: str, desc: object, errors: list[str]) -> None:
    n = len(skill_text.splitlines())
    if n > MAX_SKILL_LINES:
        errors.append(f"SKILL.md has {n} lines (budget {MAX_SKILL_LINES})")
    t = est_tokens(skill_text)
    if t > MAX_SKILL_TOKENS:
        errors.append(f"SKILL.md ~{t} tokens (budget {MAX_SKILL_TOKENS})")
    if isinstance(desc, str) and len(desc) > MAX_DESC_CHARS:
        errors.append(f"'description' is {len(desc)} chars (budget {MAX_DESC_CHARS}; spec hard cap 1024)")
    for ref in sorted((SKILL_DIR / "references").glob("*.md")):
        rl = len(ref.read_text(encoding="utf-8").splitlines())
        if rl > MAX_REF_LINES:
            errors.append(f"references/{ref.name} has {rl} lines (budget {MAX_REF_LINES})")


def check_duplicate_rules(errors: list[str]) -> None:
    """The same long rule sentence must not be stated in two reference files."""
    seen: dict[str, str] = {}
    for ref in sorted((SKILL_DIR / "references").glob("*.md")):
        text = _strip_fenced_blocks(ref.read_text(encoding="utf-8"))
        for line in text.splitlines():
            norm = re.sub(r"[^a-z0-9 ]", "", line.lower()).strip()
            if len(norm) >= 90 and not line.lstrip().startswith("|"):
                if norm in seen and seen[norm] != ref.name:
                    errors.append(f"duplicate rule text in {seen[norm]} and {ref.name}: {line.strip()[:60]!r}")
                seen.setdefault(norm, ref.name)


def check_eval_suite(errors: list[str]) -> int:
    sys.path.insert(0, str(SKILL_DIR / "scripts"))
    try:
        import graders  # noqa: PLC0415
    except ImportError:
        errors.append("scripts/graders.py not importable")
        return 0
    ids: set[str] = set()
    counts = {"dev": 0, "holdout": 0}
    trig = {True: 0, False: 0}
    for split in counts:
        path = SKILL_DIR / "evals" / split / "cases.json"
        if not path.exists():
            errors.append(f"evals/{split}/cases.json missing")
            continue
        try:
            items = json.loads(path.read_text(encoding="utf-8")).get("cases", [])
        except json.JSONDecodeError as exc:
            errors.append(f"evals/{split}/cases.json: invalid JSON -> {exc}")
            continue
        for c in items:
            counts[split] += 1
            cid = c.get("id")
            if not cid or cid in ids:
                errors.append(f"eval case id duplicate or missing: {cid!r}")
            ids.add(str(cid))
            if c.get("category") == "trigger":
                trig[bool(c.get("should_trigger"))] += 1
            else:
                for g in list(c.get("checks", [])) + list(c.get("checks_final", [])):
                    if g not in graders.GRADERS:
                        errors.append(f"eval case {cid}: unknown grader {g!r}")
    total = sum(counts.values())
    if total < MIN_EVAL_CASES:
        errors.append(f"only {total} eval cases (need {MIN_EVAL_CASES})")
    if total and not 0.15 <= counts["holdout"] / total <= 0.25:
        errors.append(f"holdout share {counts['holdout']}/{total} outside 15-25%")
    if trig[True] < 15 or trig[False] < 15:
        errors.append(f"trigger cases need >=15 positive and >=15 negative, got {trig}")
    return total


def check_versions(skill_version: str | None, errors: list[str]) -> None:
    if not skill_version:
        errors.append("metadata.version missing")
        return
    cff = SKILL_DIR / "CITATION.cff"
    if cff.exists():
        m = re.search(r"^version:\s*\"?([\w.\-]+)\"?\s*$", cff.read_text(encoding="utf-8"), re.M)
        if not m or m.group(1) != skill_version:
            errors.append(f"CITATION.cff version {m.group(1) if m else None!r} != {skill_version!r}")
    log = SKILL_DIR / "CHANGELOG.md"
    if log.exists():
        m = re.search(r"^## \[?v?(\d+\.\d+\.\d+)", log.read_text(encoding="utf-8"), re.M)
        if not m or m.group(1) != skill_version:
            errors.append(f"CHANGELOG.md top entry {m.group(1) if m else None!r} != {skill_version!r}")
    ev = SKILL_DIR / "tests" / "evals.json"
    if ev.exists():
        try:
            if json.loads(ev.read_text(encoding="utf-8")).get("version") != skill_version:
                errors.append("tests/evals.json version differs from SKILL.md version")
        except json.JSONDecodeError as exc:
            errors.append(f"tests/evals.json: invalid JSON -> {exc}")


def check_data(errors: list[str]) -> None:
    sys.path.insert(0, str(SKILL_DIR / "scripts"))
    try:
        import learner_memory  # noqa: PLC0415
        import problem_map  # noqa: PLC0415

        pm, pg = problem_map.load()
        errors.extend(f"data: {e}" for e in problem_map.validate(pm, pg))
        pats = pg.get("patterns", {})
        for target, bridges in learner_memory.PATTERN_BRIDGES.items():
            if target not in pats:
                errors.append(f"learner_memory.PATTERN_BRIDGES unknown target {target!r}")
            for anchor, _ in bridges:
                if anchor not in pats:
                    errors.append(f"learner_memory.PATTERN_BRIDGES unknown anchor {anchor!r} for {target!r}")
        for target in learner_memory.PATTERN_DEFAULT_MODALITIES:
            if target not in pats:
                errors.append(f"learner_memory.PATTERN_DEFAULT_MODALITIES unknown target {target!r}")
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"data/ not loadable: {exc}")


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runtime-only", action="store_true", help="Skip evals/dev|holdout checks (for zip installs)")
    args = ap.parse_args(argv)
    errors: list[str] = []
    warnings: list[str] = []

    if not SKILL_MD.exists():
        print("FAIL: SKILL.md not found", file=sys.stderr)
        return 1

    skill_text = SKILL_MD.read_text(encoding="utf-8")
    line_count = len(skill_text.splitlines())
    if line_count > 500:
        errors.append(f"SKILL.md has {line_count} lines (max 500 recommended)")
    elif line_count > 260:
        warnings.append(f"SKILL.md has {line_count} lines (keep lean for prompt economy)")

    try:
        fm, body = parse_frontmatter(skill_text)
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    extra_keys = set(fm.keys()) - ALLOWED_FRONTMATTER_KEYS
    if extra_keys:
        errors.append(f"Unsupported frontmatter keys for Codex/AgentSkills: {sorted(extra_keys)}")

    name = fm.get("name")
    desc = fm.get("description")
    if not isinstance(name, str) or not name:
        errors.append("Missing required 'name' field")
    else:
        if len(name) > 64:
            errors.append(f"'name' exceeds 64 chars ({len(name)})")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
            errors.append(f"'name' {name!r} violates lowercase-hyphen spec")
        if name != SKILL_DIR.name:
            errors.append(f"'name' ({name}) must match parent directory ({SKILL_DIR.name})")

    if not isinstance(desc, str) or not desc.strip():
        errors.append("Missing required 'description' field")
    else:
        if len(desc) > 1024:
            errors.append(f"'description' exceeds 1024 chars ({len(desc)})")
        if any(w in desc.lower() for w in (" i ", " you ", " my ")):
            warnings.append("'description' should stay strictly third-person")

    body_len = len(body.strip())
    if body_len == 0:
        errors.append("SKILL.md markdown body is empty")
    elif body_len > 8000:
        errors.append(f"SKILL.md body is {body_len} chars (exceeds Custom GPT 8000-char Option B claim)")

    skill_links = check_links(SKILL_MD, errors)
    refs_dir = SKILL_DIR / "references"
    if refs_dir.exists():
        for ref_file in sorted(refs_dir.glob("*.md")):
            if ref_file.resolve() not in skill_links:
                errors.append(f"SKILL.md missing markdown link to references/{ref_file.name}")

    for md_file in sorted(SKILL_DIR.rglob("*.md")):
        if md_file != SKILL_MD:
            check_links(md_file, errors)
        content = md_file.read_text(encoding="utf-8")
        rel_posix = md_file.relative_to(SKILL_DIR).as_posix()
        if rel_posix != "adapters/claude-code.md":
            for tok in BANNED_HOST_TOKENS:
                if tok in content:
                    errors.append(f"{rel_posix}: contains Claude-only token {tok}")

    chatgpt_md = SKILL_DIR / "adapters" / "chatgpt.md"
    if chatgpt_md.exists():
        blocks = extract_fenced_blocks(chatgpt_md.read_text(encoding="utf-8"))
        if not blocks:
            errors.append("adapters/chatgpt.md missing compact instruction snippet")
        elif len(blocks[0].strip()) > 1500:
            errors.append(f"adapters/chatgpt.md snippet is {len(blocks[0].strip())} chars (exceeds 1500 Free cap)")

    gemini_md = SKILL_DIR / "adapters" / "gemini.md"
    if gemini_md.exists():
        blocks = extract_fenced_blocks(gemini_md.read_text(encoding="utf-8"))
        if not blocks:
            errors.append("adapters/gemini.md missing compact Gem snippet")
        elif len(blocks[0].strip()) > 2500:
            errors.append(f"adapters/gemini.md snippet is {len(blocks[0].strip())} chars (exceeds recommended 2500 budget)")

    standalone_md = SKILL_DIR.parent.parent / "LEETCODE_INTELLIGENCE_STANDALONE.md"
    if standalone_md.exists():
        st_text = standalone_md.read_text(encoding="utf-8")
        if "v4.0.0" not in st_text.splitlines()[0]:
            errors.append("LEETCODE_INTELLIGENCE_STANDALONE.md header missing v4.0.0")
        if "TOPIC | PATTERN | WHY" in st_text:
            errors.append("LEETCODE_INTELLIGENCE_STANDALONE.md contains superseded v3 template 'TOPIC | PATTERN | WHY'")
        full_block = extract_section_block(st_text, "1. Full Standalone Prompt", "2. ChatGPT Custom Instructions")
        gpt_block = extract_section_block(st_text, "2. ChatGPT Custom Instructions", "3. Gemini Gems Prompt")
        gem_block = extract_section_block(st_text, "3. Gemini Gems Prompt")
        if full_block is None or len(full_block) > 8000:
            errors.append(f"LEETCODE_INTELLIGENCE_STANDALONE.md Full block missing or >8000 chars ({len(full_block or '')})")
        if gpt_block is None or len(gpt_block) > 1500:
            errors.append(f"LEETCODE_INTELLIGENCE_STANDALONE.md ChatGPT block missing or >1500 chars ({len(gpt_block or '')})")
        if gem_block is None or len(gem_block) > 2500:
            errors.append(f"LEETCODE_INTELLIGENCE_STANDALONE.md Gemini block missing or >2500 chars ({len(gem_block or '')})")

    for py_dir in (SKILL_DIR / "scripts", SKILL_DIR / "tests"):
        if py_dir.exists():
            for py_file in sorted(py_dir.glob("*.py")):
                try:
                    ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
                except SyntaxError as exc:
                    errors.append(f"{py_file.relative_to(SKILL_DIR)}: syntax error -> {exc}")

    eval_count = validate_evals(errors)
    meta = fm.get("metadata")
    skill_version = meta.get("version") if isinstance(meta, dict) else None
    check_budgets(skill_text, desc, errors)
    check_router(skill_text, errors)
    check_duplicate_rules(errors)
    suite_cases = 0 if args.runtime_only else check_eval_suite(errors)
    check_versions(skill_version, errors)
    check_data(errors)
    check_plugin_manifests(skill_version, errors)

    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1

    print(
        f"PASS: {SKILL_DIR.name} v{skill_version or '?'} validated ({line_count} lines, {body_len} body chars in SKILL.md, "
        f"desc={len(str(desc))} chars, {eval_count} v3 evals + {suite_cases} suite cases, budgets/router/data/versions clean)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

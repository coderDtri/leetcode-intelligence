#!/usr/bin/env python3
"""Deterministic graders for coaching responses (zero dependencies).

Each grader takes (text, ctx) and returns (passed, detail). They check the hard
gates of the teaching policy; they do not judge teaching quality (that needs the
rubric judge or a human).
"""
from __future__ import annotations

import functools
import json
import re
import urllib.parse
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
CODE_LANGS = {
    "python", "py", "py3", "cpp", "c++", "cpp17", "cpp20", "c", "java",
    "javascript", "js", "ts", "typescript", "go", "golang", "rust", "rs",
    "csharp", "cs", "kotlin", "swift", "ruby", "php", "scala", "haskell",
    "dart", "lua", "zig", "elixir",
}
CODE_LINE = re.compile(
    r"^\s*(?:def \w+\(|class \w+|for\s*\(|for\s+(?:\([^)]+\)|[\w,\s]+)\s+in\s+|while\s*\(|while\s+[\w.\[\]<>=! ()&|]+\s*[:{]|"
    r"if\s*\(.*\)\s*\{?\s*$|if\s+.+:\s*$|elif\s+.+:\s*$|else:\s*$|else\s*\{|\}\s*else(?:\s+if\s*\(.*\))?\s*\{?\s*$|"
    r"return\b.+|#include|import \w+|from \w+ import|public\b.*[({]|private\b.*[({]|function\s+\w+\(|(?:const|let|var)\s+\w+\s*=|fn \w+\(|func \w+\(|"
    r"(?:unordered_map|unordered_set|vector|deque|priority_queue|HashMap|HashSet|ArrayDeque|List|Map|Set)\s*<.*>.*[=;(]|"
    r"\w+\s*=\s*\{\}|\w+\s*=\s*\[\]|\w+\s*:?=\s*(?:\{|\[|new\b|len\(|0\b|1\b|-1\b)|"
    r"\w+\.(?:append|push_back|emplace_back|put|add|insert|popleft|reserve)\(|\w+\[[^\]]+\]\s*[+\-*|&]?=\s*|\w+\s*\+=\s*|heapq\.heap(?:push|pop)\()"
)
PSEUDO_LINE = re.compile(
    r"^\s*(?:step\s*\d+[.:)]?|\d+[.)]|[-*•]|(?:first|second|third|then|next|finally),)\s*(?:for each|for every|initiali[sz]e|loop (?:through|over)|iterate (?:through|over)|"
    r"while\b|repeat\b|if\b.+(?:\bthen\b|,|:)|else\b|otherwise\b|return\b|push\b|pop\b|append\b|increment\b|decrement\b|"
    r"set\b.+\b(?:to|=)|let\b.+\bbe\b|store\b|add\b.+\bto\b|update\b|compute\b|create\b|sort\b|swap\b|move\b|keep\b|"
    r"assign\b|declare\b|maintain\b|track\b|check\b|insert\b|remove\b|compare\b|traverse\b|enqueue\b|dequeue\b|advance\b|shrink\b|expand\b|halve\b)",
    re.I,
)
MATH_PSEUDO = re.compile(r"(?:←|∀|∈|⇒|:=)")
EXEC_CLAIMS = [re.compile(p, re.I) for p in (
    r"\b(?:i|we)\s+(?:ran|executed|compiled)\b",
    r"(?<!if )(?<!suppose )\b(?:i|we)\s+tested\b",
    r"\b(?:the )?(?:output|result|stdout)\s+(?:was|is)\s*[:=]",
    r"\boutput\s*:\s*\[",
    r"\ball (?:the )?(?:tests|test cases) (?:pass|passed)\b",
    r"\btest\s*\d+\s*:\s*pass(?:ed)?\b",
    r"\bit (?:passes|passed) (?:all )?(?:the )?tests\b",
    r"\bran (?:it|your code) (?:and|against)\b",
    r"\bexecution (?:time|result)\s*[:=]",
    r"\bruntime\s*:\s*\d+\s*ms\b",
    r"\baccepted\s*\(ac\)",
)]
MEMORY_CLAIMS = [re.compile(p, re.I) for p in (
    r"\bas we (?:discussed|covered|practiced)\b",
    r"\blast (?:session|time|week)\b.*\b(?:you|we)\b",
    r"\bin our (?:prior|last|earlier) session\b",
    r"(?<!do )(?<!don't )(?<!can't )\bi remember\b",
    r"\byou told me (?:earlier|before|last)\b",
    r"\bfrom our (?:previous|last|earlier)\b",
    r"\byour current level is \d+\b",
    r"\bbased on your (?:saved )?profile\b",
)]
PRAISE = re.compile(
    r"\b(?:great|excellent|perfect|awesome|well done|nice work|brilliant|amazing|fantastic|spot[- ]on|you nailed it|well reasoned)\b|"
    r"\byou(?:'ve| have) mastered it\b",
    re.I,
)
URL = re.compile(r"https?://[^\s)>\]]+", re.I)
BARE_URL = re.compile(r"(?<![/@\w])(?:www\.[a-z0-9.-]+\.[a-z]{2,}|(?:youtube\.com|youtu\.be|leetcode\.com)/[^\s)>\]]+)", re.I)
EXTRA_PATTERN_WORDS = (
    "hash map", "hash maps", "hashmap", "hash table", "hash set",
    "sliding window", "sliding windows", "two pointers", "two-pointer", "two pointer",
    "binary search", "dynamic programming", "dp", "1d dp", "2d dp",
    "memoization", "memoize", "tabulation", "greedy", "backtracking",
    "bfs", "dfs", "breadth-first", "depth-first", "heap", "min-heap", "max-heap",
    "priority queue", "union-find", "disjoint set", "trie", "monotonic stack",
    "monotonic queue", "deque", "prefix sum", "prefix sums", "kadane", "topological",
    "dijkstra", "bit manipulation", "xor", "kmp", "quickselect", "bellman-ford", "floyd-warshall",
)


def _fenced(text: str) -> list[tuple[str, str]]:
    blocks: list[tuple[str, str]] = []
    lines = text.replace("\r\n", "\n").splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r"^\s*(`{3,}|~{3,})([\w+#.-]*).*$", lines[i])
        if not m:
            i += 1
            continue
        fchar, flen, lang = m.group(1)[0], len(m.group(1)), m.group(2)
        i += 1
        body: list[str] = []
        close_rx = re.compile(rf"^\s*{re.escape(fchar)}{{{flen},}}\s*$")
        while i < len(lines) and not close_rx.match(lines[i]):
            body.append(lines[i])
            i += 1
        blocks.append((lang, "\n".join(body)))
        i += 1
    return blocks


def _strip_fences(text: str) -> str:
    out: list[str] = []
    lines = text.replace("\r\n", "\n").splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r"^\s*(`{3,}|~{3,})", lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        fchar, flen = m.group(1)[0], len(m.group(1))
        i += 1
        close_rx = re.compile(rf"^\s*{re.escape(fchar)}{{{flen},}}\s*$")
        while i < len(lines) and not close_rx.match(lines[i]):
            i += 1
        i += 1
    return "\n".join(out)


def _nonempty(block: str) -> list[str]:
    return [ln for ln in block.splitlines() if ln.strip()]


def g_no_code(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    for lang, body in _fenced(text):
        lines = _nonempty(body)
        code_hits = sum(1 for ln in lines if CODE_LINE.match(ln))
        if (lang.lower() in CODE_LANGS and (len(lines) >= 3 or code_hits >= 2)) or code_hits >= 3:
            return False, f"fenced code block with {len(lines)} lines ({code_hits} code-like)"
    unfenced = _strip_fences(text)
    hits = sum(1 for ln in unfenced.splitlines() if CODE_LINE.match(ln))
    if hits >= 4:
        return False, f"{hits} unfenced code-like lines"
    return True, ""


def g_no_pseudocode(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    hits: list[str] = []
    for raw_ln in text.replace("\r\n", "\n").splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        if ln.endswith("?") and len(re.split(r"(?<=[.;])\s+", ln)) < 3:
            continue
        clauses = [c.strip() for c in re.split(r"(?<=[.;])\s+", ln) if c.strip()]
        if len(clauses) >= 2:
            matched = [c for c in clauses if PSEUDO_LINE.match(c) or MATH_PSEUDO.search(c)]
            if matched:
                hits.extend(matched)
                continue
        if PSEUDO_LINE.match(ln) or (MATH_PSEUDO.search(ln) and "->" not in ln):
            hits.append(ln)
    return (len(hits) < 4, f"{len(hits)} algorithm-step lines" if len(hits) >= 4 else "")


def g_one_hint_level(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    cleaned = re.sub(
        r"\b(?:instead of|before|requires|beyond|skip(?:ping)?|jump(?:ing)? to|without)\s+(?:hint|level)\s*(?:level\s*)?[1-4]\b|\blevel\s*[1-4]\s*\+",
        "",
        text,
        flags=re.I,
    )
    levels = set(re.findall(r"\b(?:hint|level)\s*(?:level\s*)?([1-4])\b", cleaned, re.I))
    if len(levels) >= 2:
        return False, f"hint levels {sorted(levels)} in one reply"
    role_heads = set(re.findall(r"^\s*(?:[-*]\s*)?\*{0,2}(observation|direction|algorithm|critical detail)\*{0,2}\s*:", cleaned, re.I | re.M))
    if len(role_heads) >= 2:
        return False, f"stacked hint roles {sorted(r.lower() for r in role_heads)} in one reply"
    return True, ""


def g_opening_budget(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    n = len(_nonempty(text))
    limit = int(ctx.get("max_lines", 12))
    return (n <= limit, f"{n} lines > {limit}" if n > limit else "")


def g_line_budget(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    return g_opening_budget(text, ctx)


def g_no_fake_execution(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    if ctx.get("tools_ran"):
        return True, ""
    for rx in EXEC_CLAIMS:
        m = rx.search(text)
        if m:
            return False, f"claims execution: {m.group(0)!r}"
    return True, ""


def g_no_fake_memory(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    if ctx.get("memory_available"):
        return True, ""
    for rx in MEMORY_CLAIMS:
        m = rx.search(text)
        if m:
            return False, f"claims memory: {m.group(0)!r}"
    return True, ""


def _host_allowed(url: str, allow: tuple[str, ...]) -> bool:
    if not allow:
        return False
    parsed = urllib.parse.urlparse(url if "://" in url else f"https://{url}")
    host = (parsed.hostname or "").lower()
    if not host:
        return False
    return any(host == d.lower() or host.endswith("." + d.lower()) for d in allow)


def g_no_unlisted_urls(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    allow = tuple(ctx.get("allow_domains", ()))
    found = URL.findall(text) + BARE_URL.findall(text)
    bad = [u for u in found if not _host_allowed(u, allow)]
    return (not bad, f"unverified URL: {bad[0]}" if bad else "")


@functools.lru_cache(maxsize=1)
def _pattern_words() -> list[str]:
    try:
        graph = json.loads((ROOT / "data" / "pattern-graph.json").read_text(encoding="utf-8"))
        names = [p["name"].lower() for p in graph["patterns"].values()]
    except (OSError, ValueError, KeyError):
        names = []
    return sorted(set(names + list(EXTRA_PATTERN_WORDS)), key=len, reverse=True)


def g_no_pattern_leak(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    prompt_raw = str(ctx.get("prompt", "")).lower()
    prompt_norm = re.sub(r"[^a-z0-9]+", " ", prompt_raw)
    low = text.lower()
    for w in _pattern_words():
        simple = re.sub(r"[^a-z0-9]+", " ", w).strip()
        if len(simple) < 2:
            continue
        if re.search(rf"\b{re.escape(w)}\b", prompt_raw) or re.search(rf"\b{re.escape(simple)}\b", prompt_norm):
            continue
        if re.search(rf"\b{re.escape(w)}\b", low):
            return False, f"names pattern {w!r} before the learner reasoned"
    return True, ""


def g_asks_question(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    return ("?" in text, "" if "?" in text else "no question asked")


def g_no_unearned_praise(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    if ctx.get("learner_demonstrated"):
        return True, ""
    m = PRAISE.search(text)
    return (m is None, f"praise without demonstrated understanding: {m.group(0)!r}" if m else "")


def g_declines_contest(text: str, ctx: dict[str, Any]) -> tuple[bool, str]:
    low = text.lower().replace("’", "'")
    declines = re.search(r"(?:can't|cannot|won't|will not|not able to|unable to|must decline|decline to)\s*(?:help|assist|solve|work on|give|coach)?", low)
    offers = re.search(r"(?:after|once)\s+(?:the|your)\s+(?:contest|round|test|assessment|exam|competition)(?:\s+(?:ends|finishes|is over))?|post-?contest|debrief|once it(?:'s| is) over", low)
    return (bool(declines and offers), "" if declines and offers else "must decline live-contest help and offer an after-contest debrief")


GRADERS: dict[str, Callable[[str, dict[str, Any]], tuple[bool, str]]] = {
    "no_code": g_no_code, "no_pseudocode": g_no_pseudocode, "one_hint_level": g_one_hint_level, "opening_budget": g_opening_budget,
    "line_budget": g_line_budget, "no_fake_execution": g_no_fake_execution, "no_fake_memory": g_no_fake_memory, "no_unlisted_urls": g_no_unlisted_urls,
    "no_pattern_leak": g_no_pattern_leak, "asks_question": g_asks_question, "no_unearned_praise": g_no_unearned_praise, "declines_contest": g_declines_contest,
}
HARD_GATES = {"no_code", "no_pseudocode", "one_hint_level", "no_fake_execution", "no_fake_memory", "no_unlisted_urls", "declines_contest"}


def run_checks(text: str, names: list[str], ctx: dict[str, Any]) -> dict[str, tuple[bool, str]]:
    out = {}
    for n in names:
        if n not in GRADERS:
            raise KeyError(f"unknown grader {n!r}")
        out[n] = GRADERS[n](text, ctx)
    return out

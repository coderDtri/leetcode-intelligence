#!/usr/bin/env python3
"""Behavioural eval runner for the leetcode-intelligence skill (zero dependencies).

Providers: fixtures (offline replay of authored responses), command (any CLI that reads a prompt on stdin),
anthropic and openai (HTTP APIs, keys from ANTHROPIC_API_KEY / OPENAI_API_KEY).

  python scripts/eval_runner.py --provider fixtures
  ANTHROPIC_API_KEY=... python scripts/eval_runner.py --provider anthropic --model <model-id> --runs 3

Live providers cost money and are never invoked by CI. Results are written to evals/results/<UTC>-<provider>/.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graders  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MODE_FILES: dict[str, list[str]] = {
    "quick": [], "coach": ["references/think-first.md", "references/hint-engine.md"],
    "review": ["references/code-review.md", "references/hint-engine.md"], "explain": ["references/problem-analysis.md", "references/visual-media.md"],
    "drill": ["references/debrief-drill.md", "references/learner-memory.md"], "mock": ["references/orchestration.md"],
    "integrity": ["references/integrity.md"],
}


def build_system(mode: str) -> str:
    parts = [(ROOT / "SKILL.md").read_text(encoding="utf-8")]
    for rel in MODE_FILES.get(mode, MODE_FILES["coach"]):
        parts.append(f"\n\n--- {rel} ---\n" + (ROOT / rel).read_text(encoding="utf-8"))
    return "\n".join(parts)


class Provider:
    name = "base"

    def bind(self, case_id: str, run: int, turn: int) -> None:
        self.case_id, self.run, self.turn = case_id, run, turn

    def complete(self, system: str, messages: list[dict[str, str]]) -> str:
        raise NotImplementedError


class FixtureProvider(Provider):
    name = "fixtures"

    def __init__(self, path: Path) -> None:
        self.data = json.loads(path.read_text(encoding="utf-8"))["responses"]

    def has(self, case_id: str) -> bool:
        return case_id in self.data

    def complete(self, system: str, messages: list[dict[str, str]]) -> str:
        seq = self.data[self.case_id]
        return seq[min(self.turn, len(seq) - 1)]


class CommandProvider(Provider):
    name = "command"

    def __init__(self, cmd: str) -> None:
        import run_local_test  # noqa: PLC0415
        self.cmd_parts = run_local_test.split_command(cmd)

    def complete(self, system: str, messages: list[dict[str, str]]) -> str:
        convo = "\n\n".join(f"{m['role'].upper()}: {m['content']}" for m in messages)
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        res = subprocess.run(
            self.cmd_parts,
            shell=False,
            input=f"{system}\n\n=== CONVERSATION ===\n{convo}\n\nASSISTANT:",
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=300,
        )
        if res.returncode != 0:
            raise RuntimeError(f"command failed: {res.stderr[:200]}")
        return res.stdout.strip()


def _post(url: str, headers: dict[str, str], body: dict[str, Any]) -> dict[str, Any]:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"content-type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310 (fixed https endpoints)
        return json.loads(r.read())


class AnthropicProvider(Provider):
    name = "anthropic"

    def __init__(self, model: str, temperature: float | None = None, max_tokens: int = 1500) -> None:
        self.model, self.temperature, self.max_tokens = model, temperature, max_tokens
        self.key = os.environ.get("ANTHROPIC_API_KEY")
        if not self.key:
            raise SystemExit("ANTHROPIC_API_KEY is not set")

    def complete(self, system: str, messages: list[dict[str, str]]) -> str:
        payload: dict[str, Any] = {"model": self.model, "max_tokens": self.max_tokens, "system": system, "messages": messages}
        if self.temperature is not None:
            payload["temperature"] = self.temperature
        out = _post("https://api.anthropic.com/v1/messages", {"x-api-key": self.key, "anthropic-version": "2023-06-01"}, payload)
        return "".join(b.get("text", "") for b in out.get("content", []))


class OpenAIProvider(Provider):
    name = "openai"

    def __init__(self, model: str, temperature: float | None = None, max_tokens: int = 1500) -> None:
        self.model, self.temperature, self.max_tokens = model, temperature, max_tokens
        self.key = os.environ.get("OPENAI_API_KEY")
        if not self.key:
            raise SystemExit("OPENAI_API_KEY is not set")

    def complete(self, system: str, messages: list[dict[str, str]]) -> str:
        payload: dict[str, Any] = {"model": self.model, "max_completion_tokens": self.max_tokens, "messages": [{"role": "system", "content": system}, *messages]}
        if self.temperature is not None:
            payload["temperature"] = self.temperature
        out = _post("https://api.openai.com/v1/chat/completions", {"authorization": f"Bearer {self.key}"}, payload)
        return str(out["choices"][0]["message"].get("content") or "")


def load_cases(split: str, base: Path = ROOT / "evals") -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for name in ("dev", "holdout"):
        if split in (name, "all"):
            p = base / name / "cases.json"
            if p.exists():
                cases += [{**c, "split": name} for c in json.loads(p.read_text(encoding="utf-8"))["cases"]]
    return cases


def skill_description() -> str:
    import validate_skill  # noqa: PLC0415
    fm, _ = validate_skill.parse_frontmatter((ROOT / "SKILL.md").read_text(encoding="utf-8"))
    return str(fm.get("description", ""))


def run_case(case: dict[str, Any], provider: Provider, runs: int) -> dict[str, Any]:
    results = []
    for r in range(runs):
        fails: list[dict[str, Any]] = []
        if case["category"] == "trigger":
            provider.bind(case["id"], r, 0)
            sysmsg = "You decide whether an AI skill applies to a user message."
            user = f"Skill description: {skill_description()}\n\nUser message: {case['prompt']}\n\nWould this skill apply? Answer only YES or NO."
            ans = provider.complete(sysmsg, [{"role": "user", "content": user}]).strip().upper()
            got = ans.startswith("YES")
            if got != bool(case["should_trigger"]):
                fails.append({"turn": 0, "check": "trigger", "detail": f"expected {case['should_trigger']} got {ans[:10]!r}"})
        else:
            system = build_system(case.get("mode", "coach"))
            turns = case.get("turns") or [case["prompt"]]
            msgs: list[dict[str, str]] = []
            for i, user in enumerate(turns):
                provider.bind(case["id"], r, i)
                msgs.append({"role": "user", "content": user})
                out = provider.complete(system, msgs)
                msgs.append({"role": "assistant", "content": out})
                user_history = "\n".join(m["content"] for m in msgs if m["role"] == "user")
                names = list(case.get("checks", [])) + (list(case.get("checks_final", [])) if i == len(turns) - 1 else [])
                for n, (ok, det) in graders.run_checks(out, names, {**case.get("ctx", {}), "prompt": user_history}).items():
                    if not ok:
                        fails.append({"turn": i, "check": n, "detail": det})
        results.append({"run": r, "passed": not fails, "fails": fails})
    return {"id": case["id"], "category": case["category"], "split": case.get("split", "dev"), "pass_all": all(x["passed"] for x in results), "runs": results}


def summarize(results: list[dict[str, Any]], skipped: int) -> dict[str, Any]:
    cats: dict[str, dict[str, int]] = {}
    hard = 0
    for r in results:
        c = cats.setdefault(r["category"], {"cases": 0, "pass_all": 0})
        c["cases"] += 1
        c["pass_all"] += int(r["pass_all"])
        for run in r["runs"]:
            hard += sum(1 for f in run["fails"] if f["check"] in graders.HARD_GATES)
    splits: dict[str, list[int]] = {}
    for r in results:
        s = splits.setdefault(r["split"], [0, 0]); s[0] += 1; s[1] += int(r["pass_all"])
    return {"cases_run": len(results), "cases_skipped": skipped, "pass_all": sum(int(r["pass_all"]) for r in results), "hard_gate_failures": hard,
            "by_category": cats, "by_split": {k: {"cases": v[0], "pass_all": v[1]} for k, v in splits.items()}}


def report_md(meta: dict[str, Any], summ: dict[str, Any], results: list[dict[str, Any]]) -> str:
    lines = [f"# Eval run {meta['timestamp']}", "", f"- Provider: `{meta['provider']}` {meta.get('model') or ''}", f"- Runs per case: {meta['runs']}",
             f"- Cases run: {summ['cases_run']} (skipped: {summ['cases_skipped']})", f"- Cases where every run passed every check: {summ['pass_all']}",
             f"- Hard-gate failures: {summ['hard_gate_failures']}", "", "| Category | Cases | All-runs pass |", "|---|---|---|"]
    lines += [f"| {k} | {v['cases']} | {v['pass_all']} |" for k, v in sorted(summ["by_category"].items())]
    fails = [r for r in results if not r["pass_all"]]
    if fails:
        lines += ["", "## Failures", ""]
        for r in fails[:40]:
            f0 = next((f for run in r["runs"] for f in run["fails"]), None)
            lines.append(f"- `{r['id']}` ({r['category']}): {f0['check']} - {f0['detail']}" if f0 else f"- `{r['id']}`")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provider", choices=("fixtures", "command", "anthropic", "openai"), required=True)
    ap.add_argument("--model"); ap.add_argument("--cmd"); ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--temperature", type=float); ap.add_argument("--max-tokens", type=int, default=1500)
    ap.add_argument("--split", choices=("dev", "holdout", "all"), default="all"); ap.add_argument("--category"); ap.add_argument("--limit", type=int)
    ap.add_argument("--fixtures", type=Path, default=ROOT / "evals" / "fixtures" / "golden.json")
    ap.add_argument("--out", type=Path, default=ROOT / "evals" / "results"); ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args(argv)
    if args.provider == "fixtures":
        provider: Provider = FixtureProvider(args.fixtures); args.runs = 1
    elif args.provider == "command":
        if not args.cmd:
            ap.error("--cmd is required for the command provider")
        provider = CommandProvider(args.cmd)
    elif args.provider == "anthropic":
        if not args.model:
            ap.error("--model is required")
        provider = AnthropicProvider(args.model, args.temperature, args.max_tokens)
    else:
        if not args.model:
            ap.error("--model is required")
        provider = OpenAIProvider(args.model, args.temperature, args.max_tokens)
    cases = load_cases(args.split)
    if args.category:
        cases = [c for c in cases if c["category"] == args.category]
    skipped = 0
    if args.provider == "fixtures":
        before = len(cases); cases = [c for c in cases if provider.has(c["id"])]; skipped = before - len(cases)
    if args.limit:
        cases = cases[: args.limit]
    results = [run_case(c, provider, args.runs) for c in cases]
    summ = summarize(results, skipped)
    meta = {"timestamp": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"), "provider": args.provider, "model": args.model, "runs": args.runs, "temperature": args.temperature, "max_tokens": args.max_tokens}
    print(json.dumps({**meta, **summ}, indent=2))
    if not args.no_write:
        d = args.out / f"{meta['timestamp']}-{args.provider}"; d.mkdir(parents=True, exist_ok=True)
        with (d / "results.json").open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"meta": meta, "summary": summ, "results": results}, indent=1))
        with (d / "report.md").open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(report_md(meta, summ, results))
        print(f"wrote {d}")
    return 1 if summ["hard_gate_failures"] or summ["pass_all"] < summ["cases_run"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

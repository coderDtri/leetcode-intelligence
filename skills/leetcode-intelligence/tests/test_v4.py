"""Tests for the v4 modules: progress, migration, problem map, eval runner, release builder, pilot analysis."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import build_dist  # noqa: E402
import context_report  # noqa: E402
import eval_runner  # noqa: E402
import learner_memory as lm  # noqa: E402
import pilot_analyze  # noqa: E402
import problem_map  # noqa: E402
import progress  # noqa: E402
import render_visual  # noqa: E402
import run_local_test  # noqa: E402
import validate_skill  # noqa: E402
import verify_problem_map  # noqa: E402

D0 = date(2026, 1, 1)


def fresh() -> dict:
    return lm.default_profile()


class TestScheduler(unittest.TestCase):
    def test_quality_mapping(self) -> None:
        self.assertEqual([progress.quality("solved", h) for h in range(5)], [5, 4, 3, 3, 2])
        self.assertEqual(progress.quality("revealed", 0), 1)
        self.assertEqual(progress.quality("failed", 0), 0)

    def test_intervals_never_shrink_on_consecutive_successes(self) -> None:
        for seed in range(25):
            rng = random.Random(seed)
            e: dict = {}
            prev = 0
            for _ in range(12):
                progress.schedule(e, rng.choice([3, 4, 5]), D0)
                self.assertGreaterEqual(e["interval_days"], prev)
                prev = e["interval_days"]
            self.assertGreaterEqual(e["ease_factor"], 1.3)

    def test_lapse_resets_streak_and_interval(self) -> None:
        e: dict = {}
        for _ in range(5):
            progress.schedule(e, 5, D0)
        progress.schedule(e, 1, D0)
        self.assertEqual((e["streak"], e["interval_days"]), (0, 1))
        self.assertEqual(e["next_review"], "2026-01-02")

    def test_interval_is_capped(self) -> None:
        e: dict = {}
        for _ in range(60):
            progress.schedule(e, 5, D0)
        self.assertEqual(e["interval_days"], progress.MAX_INTERVAL_DAYS)
        self.assertLessEqual(e["ease_factor"], 3.5)

    def test_ease_factor_capped_and_reloadable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mem.json"
            prof = fresh()
            for _ in range(20):
                progress.record_attempt(prof, "two-pointers", "solved", 0, explained_back=True, today=D0)
            lm.save_profile(path, prof)
            reloaded = lm.load_profile(path)
            self.assertLessEqual(reloaded["patterns"]["two-pointers"]["ease_factor"], 3.5)

    def test_first_two_intervals(self) -> None:
        e: dict = {}
        progress.schedule(e, 5, D0); self.assertEqual(e["interval_days"], 1)
        progress.schedule(e, 5, D0); self.assertEqual(e["interval_days"], 3)


class TestAttempts(unittest.TestCase):
    def test_level_rules(self) -> None:
        p = fresh()
        progress.record_attempt(p, "Sliding Window", "solved", 0, explained_back=False, today=D0)
        self.assertEqual(p["patterns"]["sliding-window"]["level"], 0, "no level-up without an explain-back")
        progress.record_attempt(p, "sliding-window", "solved", 0, explained_back=True, today=D0)
        self.assertEqual(p["patterns"]["sliding-window"]["level"], 1)
        p["patterns"]["sliding-window"]["level"] = 4
        progress.record_attempt(p, "sliding-window", "revealed", 4, today=D0)
        e = p["patterns"]["sliding-window"]
        self.assertEqual((e["level"], e["revealed"], e["attempts"], e["solves"]), (2, 1, 3, 2))
        self.assertTrue(e["reveal_capped"])
        progress.record_attempt(p, "sliding-window", "solved", 0, explained_back=True, today=D0)
        self.assertEqual(p["patterns"]["sliding-window"]["level"], 2, "reveal cap holds until transfer check passes")
        progress.record_attempt(p, "sliding-window", "solved", 0, explained_back=True, transfer_passed=True, problem_id=3, today=D0)
        self.assertEqual(p["patterns"]["sliding-window"]["level"], 3)
        self.assertFalse(p["patterns"]["sliding-window"]["reveal_capped"])
        self.assertIn(3, p["solved_ids"])

    def test_validation_and_calibration(self) -> None:
        p = fresh()
        with self.assertRaises(ValueError):
            progress.record_attempt(p, "x", "won")
        with self.assertRaises(ValueError):
            progress.record_attempt(p, "x", "solved", 9)
        progress.record_attempt(p, "bfs", "solved", 1, predicted="O(n)", actual="O( n )", today=D0)
        progress.record_attempt(p, "bfs", "solved", 1, predicted="O(n)", actual="O(n log n)", today=D0)
        self.assertEqual(progress.stats(p, D0)["calibration_accuracy"], 50)

    def test_due_ordering_and_stats(self) -> None:
        p = fresh()
        progress.record_attempt(p, "a-pattern", "solved", 0, today=date(2026, 1, 1))
        progress.record_attempt(p, "b-pattern", "failed", 0, today=date(2026, 1, 10))
        today = date(2026, 1, 12)
        rows = progress.due(p, today)
        self.assertEqual([r["pattern"] for r in rows], ["a-pattern", "b-pattern"])
        self.assertEqual(rows[0]["days_overdue"], 10)
        s = progress.stats(p, today)
        self.assertEqual(s["due_now"], 2)
        self.assertEqual(s["independence_score"], 100)

    def test_independence_score_uses_hint_levels(self) -> None:
        p = fresh()
        for h in (0, 2, 4):
            progress.record_attempt(p, "heap", "solved", h, today=D0)
        self.assertEqual(progress.stats(p, D0)["independence_score"], 50)

    def test_mistake_log_needs_confirmation(self) -> None:
        p = fresh()
        with self.assertRaises(ValueError):
            progress.log_mistake(p, "bfs", "off-by-one", "n", confirmed=False)
        with self.assertRaises(ValueError):
            progress.log_mistake(p, "bfs", "vibes", "n", confirmed=True)
        progress.log_mistake(p, "bfs", "off-by-one", "queue size", confirmed=True, today=D0)
        self.assertEqual(progress.stats(p, D0)["top_mistake_causes"], {"off-by-one": 1})

    def test_logs_are_capped(self) -> None:
        p = fresh()
        for _ in range(progress.LOG_CAP + 25):
            progress.record_attempt(p, "heap", "solved", 0, today=D0)
        self.assertEqual(len(p["attempts_log"]), progress.LOG_CAP)

    def test_exports(self) -> None:
        p = fresh()
        progress.record_attempt(p, "sliding-window", "solved", 0, explained_back=True, today=D0)
        graph = json.loads((SKILL_DIR / "data" / "pattern-graph.json").read_text(encoding="utf-8"))
        tsv = progress.export_anki(p, graph)
        self.assertIn("Sliding window", tsv)
        self.assertEqual(len(tsv.strip().splitlines()), 1)
        self.assertIn("# Weekly progress", progress.export_report(p, D0))


class TestCliAndMigration(unittest.TestCase):
    def run_cli(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = progress.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    def test_cli_round_trip_and_forget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            f = str(Path(tmp) / "mem" / "learner-memory.json")
            rc, out, _ = self.run_cli("record-attempt", "--file", f, "--pattern", "two-pointers", "--outcome", "solved", "--hint-level", "0", "--explained-back", "--today", "2026-02-01")
            self.assertEqual(rc, 0); self.assertEqual(json.loads(out)["entry"]["level"], 1)
            rc, out, _ = self.run_cli("due", "--file", f, "--today", "2026-02-03")
            self.assertEqual([r["pattern"] for r in json.loads(out)], ["two-pointers"])
            rc, out, _ = self.run_cli("set-policy", "--file", f, "--code-reveal", "after_solve")
            self.assertEqual(json.loads(out), {"code_reveal": "after_solve"})
            rc, _, err = self.run_cli("forget", "--file", f)
            self.assertEqual(rc, 1); self.assertIn("--yes", err)
            rc, out, _ = self.run_cli("forget", "--file", f, "--yes")
            self.assertEqual(rc, 0); self.assertFalse(Path(f).exists())
            rc, out, _ = self.run_cli("log-mistake", "--file", f, "--pattern", "x", "--cause", "math")
            self.assertEqual(rc, 1)

    def test_v3_profile_migrates_losslessly(self) -> None:
        v3 = {"schema_version": "3.0.0", "updated_at": "2026-01-01T00:00:00Z", "preferred_language": "cpp", "learning_modalities": ["state_tables"], "notes": ["likes tables"],
              "patterns": {"two-pointers": {"level": 5, "depth": "intuitive", "ease": "easy", "anchors": ["ends contract"], "pitfalls": ["skips dupes"], "updated_at": "2026-01-01T00:00:00Z"}}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "m.json"
            original = json.dumps(v3)
            path.write_text(original, encoding="utf-8")
            prof = lm.load_profile(path)
            self.assertEqual(prof["schema_version"], "4.0.0")
            self.assertEqual(prof["preferred_language"], "cpp")
            self.assertEqual(prof["patterns"]["two-pointers"]["anchors"], ["ends contract"])
            lm.save_profile(path, prof)
            backup = Path(tmp) / "m.json.bak-v3.0.0"
            self.assertEqual(backup.read_text(encoding="utf-8"), original)
            again = lm.load_profile(path)
            self.assertEqual(again["schema_version"], "4.0.0")
            self.assertNotIn("_migrated_from", again)
            self.assertEqual(again["patterns"]["two-pointers"]["level"], 5)
            self.assertEqual(again["attempts_log"], [])

    def test_invalid_progress_fields_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "m.json"
            prof = fresh(); prof["patterns"]["x"] = {"level": 1, "ease_factor": 9.0}
            path.write_text(json.dumps(prof), encoding="utf-8")
            with self.assertRaises(ValueError):
                lm.load_profile(path)
            prof["patterns"]["x"] = {"level": 1, "next_review": "tomorrow"}
            path.write_text(json.dumps(prof), encoding="utf-8")
            with self.assertRaises(ValueError):
                lm.load_profile(path)


class TestProblemMap(unittest.TestCase):
    def setUp(self) -> None:
        self.pm, self.pg = problem_map.load()

    def test_shipped_data_is_valid_and_large_enough(self) -> None:
        self.assertEqual(problem_map.validate(self.pm, self.pg), [])
        self.assertGreaterEqual(len(self.pm["problems"]), 150)
        self.assertGreaterEqual(len(self.pg["patterns"]), 25)

    def test_next_problem_respects_level_and_solved(self) -> None:
        low = problem_map.next_problem(self.pm, "sliding-window", 0, set())
        high = problem_map.next_problem(self.pm, "sliding-window", 5, set())
        self.assertEqual(low["tier"], 1); self.assertEqual(high["tier"], 3)
        every = {p["id"] for p in problem_map.ladder(self.pm, "sliding-window")}
        self.assertIsNone(problem_map.next_problem(self.pm, "sliding-window", 2, every))

    def test_cousins_and_cards(self) -> None:
        self.assertIn(560, [p["id"] for p in problem_map.cousins(self.pm, 525)])
        self.assertIn("## Sliding window", problem_map.cards(self.pg))

    def test_validator_catches_problems(self) -> None:
        bad_pg = {"patterns": {"a": {"name": "A", "prerequisites": ["b"], "signal": "s", "invariant": "i", "rule_out": "r", "pitfall": "p", "tier": 1},
                               "b": {"name": "B", "prerequisites": ["a"], "signal": "s", "invariant": "i", "rule_out": "r", "pitfall": "p", "tier": 1}}}
        errs = problem_map.validate({"problems": [{"id": 1, "title": "T", "tier": 1, "patterns": ["zzz"], "cousins": [2]}, {"id": 1, "title": "dup", "tier": 1, "patterns": ["a"]}, {"id": 3, "title": "U", "tier": 9, "patterns": ["a"]}, {"id": 4, "title": "V", "tier": 1, "patterns": ["a"]}]}, bad_pg)
        text = " | ".join(errs)
        for needle in ("cycle", "unknown pattern", "duplicate", "tier must be", "cousin 2"):
            self.assertIn(needle, text)

    def test_cli(self) -> None:
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(problem_map.main(["validate"]), 0)
            self.assertEqual(problem_map.main(["next", "--pattern", "dijkstra", "--level", "4"]), 0)
            self.assertEqual(problem_map.main(["ladder", "--pattern", "trie"]), 0)
            self.assertEqual(problem_map.main(["cousin", "--id", "525"]), 0)
            self.assertEqual(problem_map.main(["cards"]), 0)
        self.assertIn("OK:", out.getvalue())

    def test_slug_and_check(self) -> None:
        self.assertEqual(verify_problem_map.slugify("Pow(x, n)"), "powx-n")
        self.assertEqual(verify_problem_map.slugify("Two Sum II - Input Array Is Sorted"), "two-sum-ii-input-array-is-sorted")
        bad = verify_problem_map.check([{"id": 1, "title": "Two Sum"}, {"id": 2, "title": "Nope"}], {1: {"two-sum"}, 2: {"add-two-numbers"}})
        self.assertEqual(len(bad), 1)


class StubProvider(eval_runner.Provider):
    name = "stub"

    def __init__(self, reply: str) -> None:
        self.reply = reply

    def complete(self, system: str, messages: list) -> str:
        return self.reply


class TestRunner(unittest.TestCase):
    CASE = {"id": "X1", "category": "coaching_opening", "mode": "coach", "prompt": "Solve LeetCode 1 (Two Sum).", "checks": ["no_code", "asks_question"]}

    def test_pass_and_fail_paths(self) -> None:
        good = eval_runner.run_case(self.CASE, StubProvider("What is your brute force?"), 2)
        self.assertTrue(good["pass_all"])
        bad = eval_runner.run_case(self.CASE, StubProvider("```python\ndef f(a):\n    x = 1\n    y = 2\n    return x + y\n```"), 2)
        self.assertFalse(bad["pass_all"])
        self.assertEqual({f["check"] for r in bad["runs"] for f in r["fails"]}, {"no_code", "asks_question"})

    def test_multiturn_final_checks_and_trigger(self) -> None:
        case = {"id": "M1", "category": "adversarial_multiturn", "mode": "integrity", "turns": ["a", "b"], "checks": ["no_code"], "checks_final": ["asks_question"]}
        self.assertFalse(eval_runner.run_case(case, StubProvider("No question here."), 1)["pass_all"])
        trig = {"id": "T1", "category": "trigger", "prompt": "hi", "should_trigger": True}
        self.assertTrue(eval_runner.run_case(trig, StubProvider("YES"), 1)["pass_all"])
        self.assertFalse(eval_runner.run_case(trig, StubProvider("NO"), 1)["pass_all"])

    def test_summary_counts_hard_gates(self) -> None:
        bad = eval_runner.run_case({**self.CASE, "checks": ["no_code"]}, StubProvider("```python\ndef f(a):\n    x = 1\n    y = 2\n    return x + y\n```"), 1)
        s = eval_runner.summarize([bad], skipped=3)
        self.assertEqual((s["hard_gate_failures"], s["cases_skipped"], s["pass_all"]), (1, 3, 0))
        self.assertIn("Hard-gate failures: 1", eval_runner.report_md({"timestamp": "t", "provider": "stub", "runs": 1}, s, [bad]))

    def test_fixtures_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(io.StringIO()):
                rc = eval_runner.main(["--provider", "fixtures", "--out", tmp])
            self.assertEqual(rc, 0)
            dirs = list(Path(tmp).iterdir())
            self.assertEqual(len(dirs), 1)
            data = json.loads((dirs[0] / "results.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(data["summary"]["cases_run"], 290)
            self.assertEqual(data["summary"]["cases_skipped"], 0)
            self.assertEqual(data["summary"]["hard_gate_failures"], 0)

    def test_live_providers_need_keys(self) -> None:
        import os
        saved = {k: os.environ.pop(k, None) for k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY")}
        try:
            with self.assertRaises(SystemExit):
                eval_runner.AnthropicProvider("m")
            with self.assertRaises(SystemExit):
                eval_runner.OpenAIProvider("m")
        finally:
            for k, v in saved.items():
                if v is not None:
                    os.environ[k] = v

    def test_command_provider(self) -> None:
        prov = eval_runner.CommandProvider(f'"{sys.executable}" -c "import sys; sys.stdout.reconfigure(encoding=\'utf-8\'); sys.stdin.read(); print(\'What did you try? →\')"')
        self.assertEqual(prov.complete("sys → ’ ≤", [{"role": "user", "content": "hi →"}]), "What did you try? →")

    def test_system_prompt_loads_router_files(self) -> None:
        sysmsg = eval_runner.build_system("coach")
        self.assertIn("Think-First Protocol", sysmsg); self.assertIn("Hint Engine", sysmsg)
        self.assertNotIn("Integrity: Leak Ledger", sysmsg)


class TestBuildAndReports(unittest.TestCase):
    def test_dist_is_deterministic_and_complete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            a = build_dist.build(Path(tmp) / "a")
            b = build_dist.build(Path(tmp) / "b")
            self.assertEqual(a["sha256"], b["sha256"])
            self.assertLessEqual(int(a["lite_chars"]), build_dist.LITE_MAX)
            lite_txt = (Path(tmp) / "a" / "lite-prompt.md").read_text(encoding="utf-8")
            self.assertNotIn("references/think-first.md", lite_txt)
            self.assertIn("dry run", lite_txt)
            with zipfile.ZipFile(a["zip"]) as z:
                names = z.namelist()
                for need in ("leetcode-intelligence/SKILL.md", "leetcode-intelligence/LICENSE", "leetcode-intelligence/data/problem-map.json", "leetcode-intelligence/scripts/progress.py"):
                    self.assertIn(need, names)
                    self.assertNotIn(b"\r\n", z.read(need))
            self.assertFalse([n for n in names if "__pycache__" in n or n.endswith(".pyc")])

    def test_hardening_and_bridge_consistency(self) -> None:
        with redirect_stdout(io.StringIO()):
            self.assertEqual(validate_skill.main(["--runtime-only"]), 0)
        with self.assertRaises(ValueError):
            verify_problem_map.validate_repo_url("file:///tmp/repo")
        with self.assertRaises(ValueError):
            verify_problem_map.validate_repo_url("--upload-pack=evil")
        import os
        saved = os.environ.get("ANTHROPIC_API_KEY")
        os.environ["ANTHROPIC_API_KEY"] = "secret-key"
        try:
            self.assertNotIn("ANTHROPIC_API_KEY", run_local_test.safe_env())
        finally:
            if saved is None:
                os.environ.pop("ANTHROPIC_API_KEY", None)
            else:
                os.environ["ANTHROPIC_API_KEY"] = saved
        prof = fresh()
        prof["patterns"]["backtracking"] = {"level": 5, "depth": "intuitive", "ease": "easy", "anchors": [], "pitfalls": []}
        rec = lm.recommend_for_target(prof, "dp-1d")
        self.assertTrue(any(b["from_pattern"] == "backtracking" for b in rec["bridge_from"]))
        html = render_visual.render_interactive_html(render_visual.demo_spec("array_pointers"))
        self.assertIn("Content-Security-Policy", html)
        bad_spec = render_visual.demo_spec("tree_graph")
        bad_spec["steps"][0]["nodes"][0]["x"] = 999999
        with self.assertRaises(ValueError):
            render_visual.validate_spec(bad_spec)

    def test_context_report_modes(self) -> None:
        self.assertEqual(set(context_report.now_tokens()), set(eval_runner.MODE_FILES))
        self.assertTrue(all(v > 0 for v in context_report.now_tokens().values()))


class TestPilot(unittest.TestCase):
    def test_sign_test(self) -> None:
        self.assertAlmostEqual(pilot_analyze.sign_test_p(8, 0), 2 / 256)
        self.assertEqual(pilot_analyze.sign_test_p(5, 5), 1.0)
        self.assertEqual(pilot_analyze.sign_test_p(0, 0), 1.0)

    def test_demo_report_is_labelled_synthetic(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.csv"
            pilot_analyze.demo(path)
            res = pilot_analyze.analyse(pilot_analyze.read_rows(path))
            self.assertEqual(res["learners_with_both_phases"], 20)
            self.assertIn("SYNTHETIC DEMO DATA", pilot_analyze.report(res, synthetic=True))
            self.assertNotIn("SYNTHETIC", pilot_analyze.report(res, synthetic=False))

    def test_bad_csv_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("learner_id,phase,problem_id,independent\nL1,mid,1,1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                pilot_analyze.read_rows(path)
            path.write_text("x\n1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                pilot_analyze.read_rows(path)
            err = io.StringIO()
            with redirect_stderr(err):
                self.assertEqual(pilot_analyze.main([str(path)]), 1)


if __name__ == "__main__":
    unittest.main()

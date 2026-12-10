"""Zero-dependency unit and integration tests for leetcode-intelligence scripts."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import learner_memory  # noqa: E402
import render_visual  # noqa: E402
import run_local_test  # noqa: E402
import validate_skill  # noqa: E402


class TestScripts(unittest.TestCase):
    """Comprehensive verification of validator, learner memory, visual renderer, and local runner."""

    def test_validate_skill_passes_on_package_and_parses_crlf(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "validate_skill.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"stdout={proc.stdout}\nstderr={proc.stderr}")
        self.assertIn("PASS:", proc.stdout)

        crlf_md = "\ufeff---\r\nname: sample\r\ndescription: \"Desc\"\r\nmetadata:\r\n  # comment\r\n  version: \"1.0.0\"\r\n---\r\nBody\r\n```text\r\nhello\r\n```\r\n"
        fm, body = validate_skill.parse_frontmatter(crlf_md)
        self.assertEqual(fm["name"], "sample")
        self.assertEqual(fm["description"], "Desc")
        self.assertEqual(fm["metadata"], {"version": "1.0.0"})
        self.assertIn("Body", body)
        self.assertEqual(validate_skill.extract_fenced_blocks(crlf_md), ["hello\n"])

    def test_learner_memory_roundtrip_bridge_and_security(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mem_file = tmp_path / "learner-memory.json"

            self.assertEqual(learner_memory.main(["init", "--file", str(mem_file)]), 0)
            self.assertTrue(mem_file.exists())

            self.assertEqual(
                learner_memory.main(
                    [
                        "set-prefs",
                        "--file",
                        str(mem_file),
                        "--language",
                        "cpp",
                        "--styles",
                        "state_tables",
                        "flowcharts",
                        "notepad_steps",
                        "--add-style",
                        "ds_diagrams",
                        "--remove-style",
                        "flowcharts",
                        "--note",
                        "DP clicks fastest\nvia 2D tables",
                    ]
                ),
                0,
            )

            self.assertEqual(
                learner_memory.main(
                    [
                        "record-pattern",
                        "--file",
                        str(mem_file),
                        "--pattern",
                        "Two Pointers",
                        "--level",
                        "5",
                        "--ease",
                        "easy",
                        "--depth",
                        "intuitive",
                        "--anchor",
                        "opposite ends contraction invariant",
                    ]
                ),
                0,
            )

            # Weak pattern (sliding-window) should NOT be used as a bridge anchor for monotonic-deque!
            self.assertEqual(
                learner_memory.main(
                    [
                        "record-pattern",
                        "--file",
                        str(mem_file),
                        "--pattern",
                        "sliding-window",
                        "--level",
                        "1",
                        "--ease",
                        "hard",
                        "--depth",
                        "surface",
                        "--pitfall",
                        "shrinking\nkey: injected",
                    ]
                ),
                0,
            )

            profile = learner_memory.load_profile(mem_file)
            self.assertEqual(profile["preferred_language"], "cpp")
            self.assertEqual(profile["learning_modalities"], ["ds_diagrams", "state_tables", "notepad_steps"])
            self.assertIn("two-pointers", learner_memory.strong_patterns(profile))
            self.assertIn("sliding-window", learner_memory.weak_patterns(profile))

            # Two-pointers IS strong -> bridges sliding-window
            rec_sw = learner_memory.recommend_for_target(profile, "Sliding Window")
            self.assertTrue(any(b["from_pattern"] == "two-pointers" for b in rec_sw["bridge_from"]))
            # Sliding-window IS weak -> must NOT bridge monotonic-deque
            rec_md = learner_memory.recommend_for_target(profile, "Monotonic Deque")
            self.assertFalse(any(b["from_pattern"] == "sliding-window" for b in rec_md["bridge_from"]))

            exported = learner_memory.export_state_block(
                profile, problem="LC\n11", pattern="two-pointers", hint_level=2
            )
            self.assertIn("LEETCODE_INTELLIGENCE_STATE", exported)
            self.assertIn("problem: LC 11", exported)
            self.assertNotIn("\nkey: injected", exported)
            self.assertIn("strong_patterns: two-pointers", exported)
            self.assertIn("weak_patterns: sliding-window", exported)

            state_file = tmp_path / "state.txt"
            state_file.write_text(exported, encoding="utf-8")
            restored_file = tmp_path / "restored.json"
            self.assertEqual(
                learner_memory.main(["import-state", "--file", str(restored_file), "--state-file", str(state_file)]), 0
            )
            restored = learner_memory.load_profile(restored_file)
            self.assertEqual(restored["patterns"]["two-pointers"]["level"], 5)
            self.assertEqual(restored["patterns"]["two-pointers"]["depth"], "intuitive")
            self.assertIn("opposite ends contraction invariant", restored["patterns"]["two-pointers"]["anchors"])
            self.assertEqual(restored["patterns"]["sliding-window"]["ease"], "hard")

            # Strong -> Weak downgrade reconciliation via import_state_block
            downgrade_block = "\n".join(
                [
                    "LEETCODE_INTELLIGENCE_STATE",
                    "weak_patterns: two-pointers",
                ]
            )
            learner_memory.import_state_block(restored, downgrade_block)
            self.assertIn("two-pointers", learner_memory.weak_patterns(restored))
            self.assertNotIn("two-pointers", learner_memory.strong_patterns(restored))

    def test_learner_memory_error_handling(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            missing = tmp_path / "does-not-exist.json"
            self.assertEqual(learner_memory.main(["show", "--file", str(missing)]), 1)

            bad_json = tmp_path / "corrupt.json"
            bad_json.write_text("{not valid json", encoding="utf-8")
            self.assertEqual(learner_memory.main(["show", "--file", str(bad_json)]), 1)

            bad_bool = tmp_path / "bad_bool.json"
            bad_bool.write_text(json.dumps({"patterns": {"bfs": {"level": True}}}), encoding="utf-8")
            self.assertEqual(learner_memory.main(["show", "--file", str(bad_bool)]), 1)

            bad_schema = tmp_path / "bad_schema.json"
            bad_schema.write_text(json.dumps({"patterns": {"bfs": "invalid"}}), encoding="utf-8")
            self.assertEqual(learner_memory.main(["show", "--file", str(bad_schema)]), 1)

            valid = tmp_path / "ok.json"
            self.assertEqual(
                learner_memory.main(["record-pattern", "--file", str(valid), "--pattern", "bfs", "--level", "9"]), 1
            )
            self.assertEqual(
                learner_memory.main(["set-prefs", "--file", str(valid), "--add-style", "unknown_style"]), 1
            )
            self.assertEqual(
                learner_memory.main(["set-prefs", "--file", str(valid), "--language", "   "]), 1
            )
            self.assertEqual(learner_memory.main(["init", "--file", str(valid)]), 0)
            self.assertEqual(
                learner_memory.main(["export-state", "--file", str(valid), "--hint-level", "7"]), 1
            )

    def test_render_visual_all_types_and_xml_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for kind in render_visual.SUPPORTED_TYPES:
                with self.subTest(kind=kind):
                    out_dir = tmp_path / f"vis-{kind}"
                    rc = render_visual.main(
                        ["--demo", kind, "--format", "both", "--out-dir", str(out_dir), "--name", f"demo-{kind}"]
                    )
                    self.assertEqual(rc, 0)
                    svg_file = out_dir / f"demo-{kind}.svg"
                    html_file = out_dir / f"demo-{kind}.html"
                    self.assertTrue(svg_file.exists())
                    self.assertTrue(html_file.exists())

                    svg_text = svg_file.read_text(encoding="utf-8")
                    root = ET.fromstring(svg_text)
                    self.assertTrue(root.tag.endswith("svg"))

                    html_text = html_file.read_text(encoding="utf-8")
                    self.assertIn("<!DOCTYPE html>", html_text)
                    self.assertIn('id="playBtn"', html_text)
                    self.assertIn("Notepad Steps", html_text)
                    self.assertIn("Step-by-Step Trace Table", html_text)

    def test_render_visual_xss_control_chars_and_validation(self) -> None:
        self.assertEqual(render_visual.slugify("CON"), "vis-con")
        self.assertEqual(render_visual.slugify("../../NUL"), "vis-nul")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spec_file = tmp_path / "xss.json"
            spec = {
                "title": "<script>alert(1)</script>\x07",
                "type": "array_pointers",
                "notepad_steps": ["<img src=x onerror=alert(2)>"],
                "steps": [
                    {
                        "values": ["<b>1</b>", -5],
                        "bars": True,
                        "pointers": {"L<x>": 0, "R": 1},
                        "note": "<b>unsafe</b>\x0b",
                        "state": {"k": "</script><script>alert(3)</script>"},
                    }
                ],
            }
            spec_file.write_text(json.dumps(spec), encoding="utf-8")
            out_dir = tmp_path / "out"
            self.assertEqual(
                render_visual.main(
                    ["--spec", str(spec_file), "--format", "both", "--out-dir", str(out_dir), "--name", "safe"]
                ),
                0,
            )
            svg = (out_dir / "safe.svg").read_text(encoding="utf-8")
            html_doc = (out_dir / "safe.html").read_text(encoding="utf-8")
            ET.fromstring(svg)  # Well-formed XML after control-char stripping & escaping
            self.assertNotIn("<script>alert(1)</script>", svg)
            self.assertNotIn("<script>alert(1)</script>", html_doc)
            self.assertNotIn("<img src=x onerror=alert(2)>", html_doc)
            self.assertNotIn("</script><script>alert(3)</script>", html_doc)

            # Invalid specs rejected cleanly
            bad_spec = tmp_path / "bad.json"
            bad_spec.write_text('{"type": "dp_table", "steps": [{"grid": [[NaN]]}]}', encoding="utf-8")
            self.assertEqual(render_visual.main(["--spec", str(bad_spec), "--out-dir", str(out_dir)]), 1)

            bad_state = tmp_path / "bad_state.json"
            bad_state.write_text(json.dumps({"type": "stack_queue", "steps": [{"items": [1], "state": "nope"}]}), encoding="utf-8")
            self.assertEqual(render_visual.main(["--spec", str(bad_state), "--out-dir", str(out_dir)]), 1)

            bad_dp_labels = tmp_path / "bad_dp_labels.json"
            bad_dp_labels.write_text(
                json.dumps({"type": "dp_table", "steps": [{"grid": [[1]], "row_labels": 123}]}),
                encoding="utf-8",
            )
            self.assertEqual(render_visual.main(["--spec", str(bad_dp_labels), "--out-dir", str(out_dir)]), 1)

            bad_bool_act = tmp_path / "bad_bool_act.json"
            bad_bool_act.write_text(
                json.dumps({"type": "dp_table", "steps": [{"grid": [[1]], "active": [True, 0]}]}),
                encoding="utf-8",
            )
            self.assertEqual(render_visual.main(["--spec", str(bad_bool_act), "--out-dir", str(out_dir)]), 1)

    def test_run_local_test_ac_wa_re_utf8_exec_and_validation(self) -> None:
        self.assertEqual(run_local_test.split_command('python "my sol.py"'), ["python", "my sol.py"])
        with self.assertRaises(ValueError):
            run_local_test.split_command("   ")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sol = tmp_path / "sol.py"
            sol.write_text(
                "import sys\n"
                "sys.stdout.reconfigure(encoding='utf-8')\n"
                "n = int(sys.stdin.read().strip())\n"
                "print(f'ans → {n * 2} ∞')\n",
                encoding="utf-8",
            )
            inp = tmp_path / "in.txt"
            inp.write_text("21\n", encoding="utf-8")
            exp_ok = tmp_path / "ok.txt"
            exp_ok.write_text("ans → 42 ∞\r\n", encoding="utf-8")
            exp_bad = tmp_path / "bad.txt"
            exp_bad.write_text("99\n", encoding="utf-8")

            runner = SCRIPTS_DIR / "run_local_test.py"
            cmd_str = f'"{sys.executable}" "{sol}"'

            ac = subprocess.run(
                [sys.executable, "-B", str(runner), "--cmd", cmd_str, "--input", str(inp), "--expected", str(exp_ok)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(ac.returncode, 0, msg=ac.stderr)
            self.assertIn("STATUS: AC", ac.stdout)

            # Test check_links path-escape rejection
            escape_md = tmp_path / "escape.md"
            escape_md.write_text("[bad](../../../outside.md)", encoding="utf-8")
            errs: list[str] = []
            validate_skill.check_links(escape_md, errs, skill_root=tmp_path)
            self.assertTrue(any("escapes skill root" in e for e in errs))

            # Run run_local_test WITHOUT PYTHONIOENCODING/PYTHONUTF8 to verify Windows cp1252 resilience
            import os
            clean_env = {k: v for k, v in os.environ.items() if k not in {"PYTHONIOENCODING", "PYTHONUTF8"}}
            ok_no_exp = subprocess.run(
                [sys.executable, "-B", str(runner), "--cmd", cmd_str, "--input", str(inp)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=clean_env,
                check=False,
            )
            self.assertEqual(ok_no_exp.returncode, 0, msg=ok_no_exp.stderr)
            self.assertIn("STATUS: OK", ok_no_exp.stdout)
            self.assertIn("42", ok_no_exp.stdout)

            wa = subprocess.run(
                [sys.executable, "-B", str(runner), "--cmd", cmd_str, "--input", str(inp), "--expected", str(exp_bad)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(wa.returncode, 1)
            self.assertIn("STATUS: WA", wa.stdout)

            slow = tmp_path / "slow.py"
            slow.write_text("import time\ntime.sleep(2)\n", encoding="utf-8")
            tle = subprocess.run(
                [sys.executable, "-B", str(runner), "--cmd", f'"{sys.executable}" "{slow}"', "--timeout", "0.2"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(tle.returncode, 1)
            self.assertIn("STATUS: TLE", tle.stdout)

            crash = tmp_path / "crash.py"
            crash.write_text("raise RuntimeError('boom')\n", encoding="utf-8")
            re_proc = subprocess.run(
                [sys.executable, "-B", str(runner), "--cmd", f'"{sys.executable}" "{crash}"'],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(re_proc.returncode, 1)
            self.assertIn("STATUS: RE", re_proc.stdout)

            missing_exe = subprocess.run(
                [sys.executable, "-B", str(runner), "--cmd", "nonexistent_binary_xyz_123"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(missing_exe.returncode, 1)
            self.assertIn("STATUS: EXEC_ERROR", missing_exe.stdout)

            bad_timeout = subprocess.run(
                [sys.executable, "-B", str(runner), "--cmd", cmd_str, "--timeout", "0"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(bad_timeout.returncode, 2)


if __name__ == "__main__":
    unittest.main()

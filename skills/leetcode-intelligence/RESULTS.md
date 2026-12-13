# Results

Only executed runs are listed, with the command that produced them. Environment: Windows 11, Python 3.13, 2026-12-13 (plus Linux `verify_problem_map.py` run on 2026-12-12). See [PROOF.md](PROOF.md) for what is still pending.

## Executed

| Check | Command | Result |
|---|---|---|
| Validator (budgets, router, duplicates, eval suite, versions, data, plugin manifests, standalone prompt) | `python scripts/validate_skill.py` | `PASS: leetcode-intelligence v4.0.0 validated (86 lines, 6947 body chars in SKILL.md, desc=461 chars, 35 v3 evals + 292 suite cases, budgets/router/data/versions clean).` |
| Unit and integration tests | `python -m unittest discover -s tests -p "test_*.py" -v` | Ran 47 tests OK |
| Offline eval pipeline on **authored** reference responses | `python scripts/eval_runner.py --provider fixtures --no-write` | 292 cases run, 292 all-runs-pass, 0 hard-gate failures, 0 skipped (225 dev, 67 holdout) |
| Deterministic release build & runtime zip check | `python scripts/build_dist.py` | Deterministic LF-normalized `leetcode-intelligence-skill-4.0.0.zip` (`lite-prompt.md` 4069 chars <= 6000); `--runtime-only` validator pass |
| Practice-problem verification against a public listing | `python scripts/verify_problem_map.py` | verified 151/151 (executed 2026-12-12) |

The fixtures run proves the harness, graders and reports work. The responses were written by the project, so it says **nothing** about how any model behaves.

### Grader quality (project-authored examples, not model output)

| Set | Result |
|---|---|
| Dev mutants (46 leaks, bypasses and dishonest claims) | 46 caught (0 missed) |
| Dev clean replies (33, including tables, 2-line minimal fixes, meta-refusals, honest refusals) | 0 false positives |
| Fresh mutants written after tuning (10) | 10 caught (0 missed) |
| Fresh clean replies (10) | 0 false positives |

Expect real model outputs to expose gaps; the graders are heuristics (for example, a subtle single-sentence leak in plain prose can still pass).

### Context cost per mode (estimated tokens loaded; words x 1.35)

| Mode | Now tokens |
|---|---|
| quick | 1413 |
| coach | 3183 |
| review | 3427 |
| explain | 5091 |
| drill | 3370 |
| mock | 2465 |
| integrity | 2014 |

Reading: explain mode loads only `problem-analysis.md` and `visual-media.md` (two files instead of four in v3), while reply-length budgets and Staged Explain keep per-turn output compact (not measured on a live model yet).

## Not executed (and why)

| Item | Reason | How to run |
|---|---|---|
| Live behavioural eval on a real model | No API key in the local build environment | `ANTHROPIC_API_KEY=... python scripts/eval_runner.py --provider anthropic --model <id> --runs 3` |
| Head-to-head benchmark | Needs live runs of each arm | `evals/BENCHMARK.md` |
| macOS / Python 3.9 CI matrix | Local check ran on Windows + Python 3.13 | Push to GitHub and open the Actions tab |
| Learner pilot | Needs people | `docs/pilot-study-kit.md` |

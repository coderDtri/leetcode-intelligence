# Proof Ledger

Every public claim about this project and the evidence behind it. Nothing here is estimated or invented. `PENDING` means a human or a credentialed run must produce the evidence; the command is given.

| Claim | Evidence | Status |
|---|---|---|
| The skill passes its own validator (budgets, router, data, eval suite, versions) | `python scripts/validate_skill.py` | Executed, see [RESULTS.md](RESULTS.md) |
| Unit tests for scripts, scheduler, migration, graders pass | `python -m unittest discover -s tests` | Executed, see [RESULTS.md](RESULTS.md) |
| Graders catch known leaks and do not flag clean replies | `tests/test_graders.py`, `tests/test_graders_holdout.py` | Executed (on authored examples; not a model measurement) |
| 151 practice problems have matching numbers and title slugs in a public listing | `python scripts/verify_problem_map.py` | Executed once on 2026-12-12; CI re-checks weekly |
| Offline eval pipeline replays authored reference responses | `python scripts/eval_runner.py --provider fixtures` | Executed (proves the harness, not a model) |
| A real model follows the policy on the 292 eval cases | `ANTHROPIC_API_KEY=... python scripts/eval_runner.py --provider anthropic --model <id> --runs 3` | **PENDING** (needs an API key) |
| Zero solution leaks across 90+ adversarial cases on a real model | same command, `adversarial` categories | **PENDING** |
| Beats a no-skill baseline and other coaching skills on leak rate and Socratic behaviour | `evals/BENCHMARK.md` protocol | **PENDING** |
| Learners solve more problems independently with it | `docs/pilot-study-kit.md` (20 learners, 14 days) | **PENDING-HUMAN** |
| Stars, installs, testimonials | none yet | None claimed |

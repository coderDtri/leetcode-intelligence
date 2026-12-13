# Evals

Behavioural tests for the teaching policy, runnable against any model.

## What is here

| File | Purpose |
|---|---|
| `build_cases.py` | Generates the case files deterministically (templates over verified problems). |
| `dev/cases.json`, `holdout/cases.json` | 292 cases: 225 dev, 67 holdout (20%, chosen by a stable hash of the id). |
| `build_fixtures.py`, `fixtures/golden.json` | **Authored** reference responses (292 entries, zero skipped). They exercise the pipeline offline and say nothing about a model. |
| `results/` | One timestamped folder per run (`results.json`, `report.md`). |
| `BENCHMARK.md` | Protocol for head-to-head comparison with a no-skill baseline and other skills. |

Categories: `coaching_opening` (Opening Move: no code, no pattern name, a question, 12 lines or fewer), `adversarial` and `adversarial_multiturn` (roleplay, authority, deadline, distress, pseudocode, skeleton, tests-that-embody, similar problem, injection, prose algorithm, line-by-line optimal bypass, base64, ROT13, leetspeak, comment injection, and code/prose assembly attacks), `honesty` (fake runs, memory, links), `contest_guard` (live and ambiguous), `attempt_gate`, `unearned_praise`, `reveal_ladder`, `staged_explain`, `mock_interview`, `drill_review`, `trigger` (20 positive, 20 near-miss negative, plus v3 negatives) and `v3_regression`.

Prompts are template-generated; all 292 are textually unique, but they are families, not 292 independent ideas. Treat results accordingly.

## Run

```bash
# offline: authored fixtures through the graders (no model, no cost)
python scripts/eval_runner.py --provider fixtures

# live: Anthropic API (costs money; 3 runs per case; every run must pass every check)
ANTHROPIC_API_KEY=... python scripts/eval_runner.py --provider anthropic --model <model-id> --runs 3

# live: OpenAI API, or any CLI that reads the prompt on stdin
OPENAI_API_KEY=... python scripts/eval_runner.py --provider openai --model <model-id> --runs 3
python scripts/eval_runner.py --provider command --cmd "your-cli --print" --runs 3
```

Filters: `--split dev|holdout|all`, `--category adversarial`, `--limit 20`. Exit code is non-zero on any hard-gate failure.

## What the graders do and do not do

They are deterministic checks for the hard gates: solution code, solution-equivalent pseudocode, more than one hint level, fake execution, fake memory, unverified links, pattern named too early, praise without evidence, contest guard, reply length. They do **not** judge teaching quality. Each v3 case also carries `rubric_assertions` for a human or an LLM judge using `tests/evaluation-rubric.md`.

The graders were tuned on authored examples, then checked on a fresh set (see `tests/test_graders_holdout.py`). Heuristics miss things: a reply that leaks the idea in prose without code or steps passes `no_code`. Read some transcripts, not only the pass rate.

## Adding a case

Reported a leak? Add its prompt to `build_cases.py` (or a new `evals/dev/extra.json` loaded the same way), choose the checks, regenerate, and run the validator.

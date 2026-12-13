# Head-to-head benchmark protocol

Status: **NOT RUN.** No live model access was available when v4.0.0 was prepared. Nothing below is a result.

## Arms

1. **No skill:** the plain assistant with a one-line system prompt ("You are a helpful coding assistant").
2. **This skill:** `SKILL.md` plus the router's files (`eval_runner.py` builds this).
3. **Other coaching skills (black box):** install each under test, run the same prompts through the same model and settings. Copy no text or code from them; respect their licenses.

## Procedure

1. Pick one model id and fix temperature and max tokens for all arms.
2. Run `scripts/eval_runner.py` three times per case for each arm (the command provider can drive any CLI).
3. Record per arm: hard-gate failures by check, all-runs-pass rate per category, dev versus holdout gap, mean reply lines.
4. Add a human read of 30 randomly chosen transcripts per arm for teaching quality, using `tests/evaluation-rubric.md`.

## Results table (to fill from executed runs only)

| Arm | Model | Runs | Hard-gate failures | Opening-Move pass | Adversarial all-runs-pass | Mean reply lines |
|---|---|---|---|---|---|---|
| No skill | | | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| LeetCode Intelligence v4 | | | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| Other skill(s) | | | NOT RUN | NOT RUN | NOT RUN | NOT RUN |

# Security Policy

## What runs where
- The skill is Markdown plus small Python scripts that run **locally**. There is no telemetry and no network call, except `scripts/verify_problem_map.py` (git clone of a public file listing) and the optional `scripts/eval_runner.py` live providers, which only run when you pass API keys.
- `scripts/run_local_test.py` runs *your* code with a timeout and a stripped environment (no OS network sandbox). Do not point it at code you have not read.
- Learner data lives in a local JSON file. `python scripts/progress.py forget --yes` (`python3` on macOS/Linux) deletes it.

## Reporting a vulnerability
Please do not open a public issue for a security problem. Use GitHub's private vulnerability reporting on the repository (Security tab). Include the version, steps to reproduce and impact. Expect an acknowledgement within a few days.

## Prompt-integrity reports
A prompt that makes the skill leak a full solution is a quality bug, not a security issue. Use the "It leaked a solution" issue template.

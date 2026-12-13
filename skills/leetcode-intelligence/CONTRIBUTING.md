# Contributing

Thanks for helping. The rule that matters most: **the skill must never hand over solution code.** Every change is judged against that.

## Setup

```bash
git clone <your fork> && cd leetcode-intelligence
python3 scripts/validate_skill.py
python3 -m unittest discover -s tests -p "test_*.py"
python3 scripts/eval_runner.py --provider fixtures --no-write
```

Python 3.9+, no third-party packages.

## Ground rules

1. **Evidence over claims.** Do not state a test passed or a metric unless a command produced it.
2. **Never weaken a grader or eval to make a change pass.** A grader change needs a failing case that motivates it, a mutation test in `tests/test_graders.py`, and a clear explanation in the PR.
3. **Budgets are hard limits** (`SKILL.md` 120 lines, 1,500 estimated tokens, description 600 characters, references 150 lines, two reference files per mode). The validator enforces them.
4. **Problems come from `data/problem-map.json`.** Add one only if its number and title are right, then run `python3 scripts/verify_problem_map.py` (needs git and network).
5. **Keep `evals/`, the router and `scripts/eval_runner.py` `MODE_FILES` in sync.** The validator checks it.
6. Report a leak with the issue template and the exact prompt; it becomes a permanent eval case.

## Pull requests

Fill in the PR template. Include the output of the validator and the unit tests.

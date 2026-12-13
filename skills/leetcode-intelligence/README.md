<p align="center">
  <img src="assets/logo.jpg" alt="LeetCode Intelligence Logo" width="240" />
</p>

# LeetCode Intelligence: an AI coach for LeetCode and DSA practice

An open [Agent Skill](https://agentskills.io/specification) that turns your AI assistant into a **problem-solving coach**. It asks, hints and verifies, so *you* find the solution. It never hands over solution code.

Works with Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, Antigravity, ChatGPT and Vertex AI. Covers data structures, algorithms, complexity, interview practice and competitive-programming prep, in Python, C++, Java, JavaScript/TypeScript, Go, Rust and C#.

## Why it is different

- **You do the thinking.** On a new problem the coach asks what the constraints rule out and what your brute force costs. It does not name the pattern until you reason toward it (or say `reveal`).
- **Graded hints, with an attempt gate.** Observation, Direction, Algorithm, Critical detail, one level per turn, unlocked only after you try something.
- **Stuck is allowed.** A Reveal Ladder gives a worked similar example, then a conceptual walkthrough. Still no code.
- **Built to resist leaks.** A leak ledger blocks "combine your hints", role-play, claimed authority, encoded and injected requests. A contest guard declines live contests and exams.
- **It remembers and schedules reviews.** Local, zero-dependency tracking of patterns, spaced review, independence score and complexity-prediction accuracy.
- **No invented problems.** Practice problems come from a map of 151 problems whose numbers and titles were verified (`scripts/verify_problem_map.py`).
- **Honest by design.** It never claims a test run, a memory, a link or a video it did not get from a tool.
- **Lean.** The core file is under 120 lines; each task loads at most two reference files.

## Quick start

```bash
git clone https://github.com/coderDtri/leetcode-intelligence ~/.agents/skills/leetcode-intelligence
```

Then in your assistant: `/leetcode-intelligence`, paste a problem, and answer the first question. Other install paths and web-UI snippets are in [INSTALLATION.md](INSTALLATION.md).

### What it looks like (hand-written illustration, not a recorded session)

```text
You:    Solve LeetCode 1 (Two Sum). Help me start.
Coach:  Let's start with you.
        In one sentence, what is Two Sum asking for?
        Check the constraints: how large can the array get, and what does that rule out?
        What is your brute-force idea, and what would it cost?
You:    Check every pair, about n squared. At 100,000 that is 10 billion steps.
Coach:  That is exactly why it fails. While scanning once, what would you want to look up instantly?
```

## Commands

`more hint` · `reveal` · `dry run` · `debrief` · `review` · `teach me <pattern>` · `mock interview` · `visualize` · `save state` / `resume from:` · `forget`

## How it works

`SKILL.md` holds the rules and a router. Each mode loads at most two references:

| Mode | Loads |
|---|---|
| quick | none (narrow concept questions) |
| coach | `think-first.md`, `hint-engine.md` |
| review | `code-review.md`, `hint-engine.md` |
| explain | `problem-analysis.md`, `visual-media.md` |
| drill | `debrief-drill.md`, `learner-memory.md` |
| mock | `orchestration.md` |
| integrity | `integrity.md` |

Helpers (all standard-library Python): `learner_memory.py`, `progress.py`, `problem_map.py`, `render_visual.py`, `run_local_test.py`.

## Quality and evidence

- `python scripts/validate_skill.py` (`python3` on macOS/Linux) enforces budgets, router consistency, data integrity, eval-suite shape and version sync.
- `python -m unittest discover -s tests` runs the unit, migration, scheduler and grader tests (including mutation tests: known leaks must be caught).
- `evals/` holds 239 behavioural cases (183 dev, 56 holdout) for real models. See [evals/README.md](evals/README.md), [RESULTS.md](RESULTS.md) and [PROOF.md](PROOF.md) for what has and has not been measured. **Live model results are not published yet**; the run needs an API key (one command in `evals/README.md`).

## Repository layout

```text
SKILL.md  references/  scripts/  data/  adapters/  assets/   the installable skill
tests/  evals/  RESULTS.md  PROOF.md  docs/                  quality evidence and kits
```

## Contributing, security, license

[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · MIT licensed ([LICENSE](LICENSE)).

LeetCode is a trademark of its owner. This project is independent and is not affiliated with or endorsed by LeetCode.

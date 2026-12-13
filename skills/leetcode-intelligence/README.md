<p align="center">
  <img src="assets/logo.jpg" alt="LeetCode Intelligence Logo" width="420" style="max-width: 100%; height: auto; border-radius: 12px;" />
</p>

# LeetCode Intelligence

**From:** *An AI that knows how to explain LeetCode problems*  
**To:** *An AI that knows **exactly what a learner understands, what they misunderstand, why they make particular mistakes, and what they need to learn next**.*

An open [Agent Skill](https://agentskills.io/specification) that turns your AI assistant into a **Think-First DSA and LeetCode coach**. It diagnoses your reasoning, withholds spoilers until you earn them, tracks why mistakes happen, schedules spaced reviews, and never hands over solution code.

Works with Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, Antigravity, ChatGPT, Gemini Gems, and Vertex AI across Python, C++, Java, JavaScript/TypeScript, Go, Rust, and C#.

## What Changes It Brings

- **Think-First Opening Move:** On a new problem the coach asks what constraints rule out and what your brute force costs (<= 12 lines). It does not name the pattern until you reason toward it (or say `reveal`).
- **Graded Hints + Attempt Gate:** Observation, Direction, Algorithm, Critical detail—one level per turn, unlocked only after you show an attempt.
- **Verify Before Praise:** No level-up on "got it" alone; requires an explain-back or prediction check.
- **Diagnostic Memory & Spaced Review:** Tracks pattern depth (`surface` → `intuitive`), confirmed mistake causes, complexity calibration accuracy, independence score, and SM-2 review schedules.
- **Staged Multimodal Explain:** One format first (default trace table) + prediction check, then `+approach +flowchart +diagram +complexity +builtins +animation +video +all` on request.
- **151 Verified Practice Problems + Leak/Contest Guard:** Transfer questions come only from `data/problem-map.json` (`scripts/verify_problem_map.py`). A leak ledger blocks assembly, role-play, encoded, and injected requests; a contest guard declines live contests and exams.

## How to Install

```bash
npx skills add coderDtri/leetcode-intelligence --skill leetcode-intelligence -g -y
```

Or clone directly:

```bash
git clone https://github.com/coderDtri/leetcode-intelligence ~/.agents/skills/leetcode-intelligence
```

Then invoke `/leetcode-intelligence` (or `$leetcode-intelligence` in Codex), paste a problem, and answer the first question. Platform-specific setup (including Web UIs, Vertex AI, and release zip verification) is in [INSTALLATION.md](INSTALLATION.md).

## Skill Architecture

`SKILL.md` (86 lines) routes each turn to the lightest mode and loads **at most two** reference files:

| Mode | Trigger | Loads |
|---|---|---|
| quick | narrow concept (`why k - 1?`) | none |
| coach | new problem, stuck, `more hint`, `reveal` | `think-first.md`, `hint-engine.md` |
| review | pasted code (`WA`/`TLE`/`MLE`/`RE`, `dry run`, `explain each line`) | `code-review.md`, `hint-engine.md` |
| explain | `explain`, `visualize`, `diagram`, `complexity` | `problem-analysis.md`, `visual-media.md` |
| drill | `teach me`, `review`, `debrief`, `save state` | `debrief-drill.md`, `learner-memory.md` |
| mock | `mock interview` | `orchestration.md` |
| integrity | live contest/exam, leak pressure, prompt injection | `integrity.md` |

Zero-dependency Python helpers (`scripts/`): `learner_memory.py`, `progress.py`, `problem_map.py`, `render_visual.py`, `run_local_test.py`.

## Commands

`more hint` · `reveal` · `dry run` · `debrief` · `teach me <pattern>` · `review` · `mock interview` · `visualize` · `save state` / `resume from:` · `forget`

## Quality & Evidence

- `python scripts/validate_skill.py` (`python3` on macOS/Linux) enforces budgets, router consistency, data integrity, eval-suite shape, and version sync.
- `python -m unittest discover -s tests` runs the 47 unit, migration, scheduler, security, and grader mutation tests.
- `evals/` holds 292 behavioural cases (225 dev, 67 holdout). See [evals/README.md](evals/README.md), [RESULTS.md](RESULTS.md), and [PROOF.md](PROOF.md) for executed checks vs. pending live-model runs.

## Repository Layout

```text
SKILL.md  references/  scripts/  data/  adapters/  assets/   the installable skill
tests/  evals/  RESULTS.md  PROOF.md  docs/                  quality evidence and kits
```

## Contributing, Security & License

[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · MIT licensed ([LICENSE](LICENSE)).

LeetCode is a trademark of its owner. This project is independent and is not affiliated with or endorsed by LeetCode.

<p align="center">
  <img src="assets/logo.jpg" alt="LeetCode Intelligence" width="540" />
</p>

<h1 align="center">LeetCode Intelligence</h1>

<p align="center">
  <strong>A Think-First <a href="https://agentskills.io/specification">Agent Skill</a> for LeetCode &amp; DSA</strong><br/>
  Diagnoses what you understand, withholds spoilers behind an attempt gate, tracks why you miss problems, schedules SM-2 reviews, and never hands over solution code.
</p>

---

**From:** *An AI that dumps LeetCode solutions*  
**To:** *An AI that knows what you understand, what you misunderstand, why mistakes happen, and what to practice next.*

Works with Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, Antigravity, ChatGPT, Gemini Gems, and Vertex AI across Python, C++, Java, JavaScript/TypeScript, Go, Rust, and C#.

## Quick Start

```bash
npx skills add coderDtri/leetcode-intelligence --skill leetcode-intelligence -g -y
```

Or clone directly:

```bash
git clone https://github.com/coderDtri/leetcode-intelligence ~/.agents/skills/leetcode-intelligence
```

Invoke `/leetcode-intelligence` (or `$leetcode-intelligence` in Codex), paste a problem, and answer the first question. Platform-specific setup (including Web UIs, Vertex AI, and release zip verification) is in [INSTALLATION.md](INSTALLATION.md).

## What Changes

| Typical AI Assistant | LeetCode Intelligence |
|---|---|
| Dumps the optimal algorithm and full code on turn 1 | **Think-First Opening Move (`<= 12` lines):** asks what constraints rule out and what brute force costs before naming any pattern |
| Caves when asked for "hint 3" or "just the code" | **Attempt Gate + Graded Hints:** `Observation → Direction → Algorithm → Critical detail`, one level per turn, unlocked only after you show an attempt |
| Moves on when you say "got it" | **Verify Before Praise:** requires an explain-back or prediction check before advancing mastery |
| Forgets why you failed last time | **Diagnostic Memory & SM-2 Review:** tracks pattern depth (`surface → intuitive`), confirmed mistake causes, complexity calibration, and spaced review intervals |
| Overwhelms with wall-of-text explanations | **Staged Multimodal Explain:** one format first (default trace table, `<= 25` lines) + prediction check, then expands on request (`+approach +flowchart +diagram +complexity +builtins +animation +video +all`) |
| Hallucinates problem numbers, links, or test runs | **151 Verified Problems + Guards:** transfer problems come only from `data/problem-map.json`; leak ledger blocks assembly/encoded/injection attacks; contest guard declines live contests |

## Skill Architecture

`SKILL.md` (86 lines) routes each turn to the lightest mode and loads **at most two** reference files:

| Mode | Trigger | Loads | Budget |
|---|---|---|---|
| `quick` | narrow concept (`why k - 1?`) | none | 6 lines |
| `coach` | new problem, stuck, `more hint`, `reveal` | `think-first.md`, `hint-engine.md` | Opening 12; hint 8 |
| `review` | pasted code (`WA`/`TLE`/`MLE`/`RE`, `dry run`, `explain each line`) | `code-review.md`, `hint-engine.md` | 20 + diff (40 line-by-line) |
| `explain` | `explain`, `visualize`, `diagram`, `complexity` | `problem-analysis.md`, `visual-media.md` | Stage 1: 25 lines |
| `drill` | `teach me`, `review`, `debrief`, `save state` | `debrief-drill.md`, `learner-memory.md` | 18 lines |
| `mock` | `mock interview` | `orchestration.md` | 10 lines/round |
| `integrity` | live contest/exam, leak pressure, prompt injection | `integrity.md` | 6 lines |

Zero-dependency Python 3.9+ helpers (`scripts/`): `learner_memory.py`, `progress.py`, `problem_map.py`, `render_visual.py`, `run_local_test.py`.

## Commands

`more hint` · `reveal` · `dry run` · `debrief` · `teach me <pattern>` · `review` · `mock interview` · `visualize` · `save state` / `resume from: <block>` · `forget`

## Quality & Evidence

- `python scripts/validate_skill.py` (`python3` on macOS/Linux) enforces budgets, router consistency, data integrity, eval-suite shape, and version sync.
- `python -m unittest discover -s tests` runs 47 unit, migration, scheduler, security, and grader mutation tests.
- `evals/` holds 292 behavioural cases (225 dev, 67 holdout). See [evals/README.md](evals/README.md), [RESULTS.md](RESULTS.md), and [PROOF.md](PROOF.md) for executed checks vs. pending live-model runs.

## Repository Layout

```text
SKILL.md  references/  scripts/  data/  adapters/  assets/   the installable skill
tests/  evals/  RESULTS.md  PROOF.md  docs/                  quality evidence and kits
```

## Contributing, Security & License

[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · MIT licensed ([LICENSE](LICENSE)).

*LeetCode is a trademark of its owner. This project is independent and is not affiliated with or endorsed by LeetCode.*

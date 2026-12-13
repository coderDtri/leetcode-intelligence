<p align="center">
  <img src="assets/logo.jpg" alt="LeetCode Intelligence Logo" width="420" style="max-width: 100%; height: auto; border-radius: 12px;" />
</p>

<h1 align="center">LeetCode Intelligence</h1>

<p align="center">
  <strong>From:</strong> <em>An AI that knows how to explain LeetCode problems</em><br/>
  <strong>To:</strong> <em>An AI that knows <strong>exactly what a learner understands, what they misunderstand, why they make particular mistakes, and what they need to learn next</strong>.</em>
</p>

An open [Agent Skill](https://agentskills.io/specification) and multi-host plugin that turns your AI assistant into a **Think-First DSA and LeetCode coach**. It diagnoses your mental model, withholds spoilers until you reason toward them, tracks why you miss problems, schedules spaced reviews, and never hands over solution code.

Works with **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **GitHub Copilot**, **Antigravity**, **ChatGPT**, **Gemini Gems**, and **Vertex AI**.

---

## What Changes It Brings

| Typical AI Assistant | LeetCode Intelligence |
|---|---|
| Dumps the optimal algorithm and full code on turn 1 | **Think-First Opening Move (<= 12 lines):** asks what constraints rule out and what your brute force costs before naming any pattern |
| Gives away answers when asked for "hint 3" or "just the code" | **Attempt Gate + Graded Hints:** Observation → Direction → Algorithm → Critical detail, one level per turn, unlocked only after you show an attempt |
| Moves on when you say "got it" | **Verify Before Praise:** requires a 1-line explain-back or prediction check before advancing mastery |
| Forgets why you failed last time | **Diagnostic Memory & Spaced Review:** tracks pattern depth (`surface` → `intuitive`), confirmed mistake causes (`off-by-one`, `state-tracking`, etc.), complexity calibration accuracy, independence score, and SM-2 review intervals |
| Overwhelms with wall-of-text explanations | **Staged Multimodal Explain:** starts with one format (default trace table) + prediction check, then expands on request (`+approach`, `+flowchart`, `+diagram`, `+complexity`, `+builtins`, `+animation`, `+video`) |
| Hallucinates problem numbers, links, or test runs | **151 Verified Problems + Honesty & Leak Guards:** transfer problems come only from a verified map; leak ledger blocks assembly/encoded/injection attacks; contest guard declines live contests |

---

## How to Install

### Option 1 — Universal CLI (`npx skills`)
```bash
npx skills add coderDtri/leetcode-intelligence --skill leetcode-intelligence -g -y
```

### Option 2 — Clone Directly
```bash
git clone https://github.com/coderDtri/leetcode-intelligence ~/.agents/skills/leetcode-intelligence
```

### Option 3 — Windows PowerShell Installer (All Local AI Tools)
Installs into `.agents`, `.claude`, `.codex`, `.gemini`, `.cursor`, and `.copilot`:
```powershell
git clone https://github.com/coderDtri/leetcode-intelligence
cd leetcode-intelligence
powershell -ExecutionPolicy Bypass -File .\install-leetcode-intelligence.ps1
```

### Option 4 — Web UIs (ChatGPT / Gemini Gems / Claude Projects) & Release Zip
- Download `leetcode-intelligence-skill-4.0.0.zip` or `lite-prompt.md` from [GitHub Releases](https://github.com/coderDtri/leetcode-intelligence/releases), or copy the ready-to-paste prompts from [LEETCODE_INTELLIGENCE_STANDALONE.md](LEETCODE_INTELLIGENCE_STANDALONE.md).
- Full platform-by-platform instructions (Antigravity, Claude Code, Codex, Cursor, Gemini, ChatGPT, Vertex AI): [skills/leetcode-intelligence/INSTALLATION.md](skills/leetcode-intelligence/INSTALLATION.md).

---

## Skill Architecture

`leetcode-intelligence` uses **progressive disclosure** so only the instructions needed for the current turn load into context:

```text
User prompt
   │
   ▼
SKILL.md (86 lines: Non-Negotiables + 7-Mode Router)
   ├── quick      ──▶ (no extra file)                 · narrow concept Qs (<= 6 lines)
   ├── coach      ──▶ think-first.md + hint-engine.md · Opening Move, Attempt Gate, R1/R2
   ├── review     ──▶ code-review.md + hint-engine.md · WA/TLE/MLE/RE, dry run, line-by-line
   ├── explain    ──▶ problem-analysis.md + visual-media.md · staged explain (<= 25 lines first)
   ├── drill      ──▶ debrief-drill.md + learner-memory.md  · teach me, review, debrief, save state
   ├── mock       ──▶ orchestration.md                · mock interview + rubric score block
   └── integrity  ──▶ integrity.md                    · leak ledger, contest guard, injection defense
```

### Core Components (`skills/leetcode-intelligence/`)
- **[SKILL.md](skills/leetcode-intelligence/SKILL.md)** & **`references/`** — Core policy, router, 11 focused reference guides (each <= 150 lines; max 2 loaded per turn).
- **`scripts/` (zero-dependency Python 3.10+ stdlib):**
  - `learner_memory.py` — Tracks language, preferred learning modalities, pattern depth/ease, mental anchors, and bridges from strong patterns to new ones.
  - `progress.py` — SM-2 spaced review (`due`), `record-attempt` (with reveal-cap lock & complexity calibration), confirmed mistake log (`log-mistake`), `stats`, Anki export, and `forget --yes`.
  - `problem_map.py` & `data/` — 151 verified practice problems (`problem-map.json`) and a 26-pattern prerequisite graph (`pattern-graph.json`).
  - `render_visual.py` — Generates offline `.svg` diagrams and interactive `.html` step-by-step walkthrough players.
  - `run_local_test.py` — Timeout-enforced local test runner with a stripped environment for learner-owned code.
- **`adapters/`** — Host-specific wiring for Antigravity, Claude Code, Codex, Cursor, Gemini CLI/Gems, ChatGPT, and Vertex AI.
- **`evals/` & `tests/`** — 292 behavioural eval cases (`225` dev, `67` holdout), deterministic anti-leak graders, and 47 unit/integration/mutation tests.

### Commands That Work Anywhere
`more hint` · `reveal` · `dry run` · `debrief` · `teach me <pattern>` · `review` · `mock interview` · `visualize` · `save state` / `resume from: <block>` · `forget`

---

## Quality, Evidence & Verification

```bash
python skills/leetcode-intelligence/scripts/validate_skill.py
python -m unittest discover -s skills/leetcode-intelligence/tests -p "test_*.py" -v
python skills/leetcode-intelligence/scripts/eval_runner.py --provider fixtures --no-write
```

- See [skills/leetcode-intelligence/RESULTS.md](skills/leetcode-intelligence/RESULTS.md) and [skills/leetcode-intelligence/PROOF.md](skills/leetcode-intelligence/PROOF.md) for what has been executed (validator, 47 unit/mutation tests, 292 authored fixture evals, 151/151 problem-map verification) and what is still pending (live model API evals and human learner pilot).

See [SECURITY.md](SECURITY.md) and [LICENSE](LICENSE) for security and MIT license details.

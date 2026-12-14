<p align="center">
  <img src="assets/logo.jpg" alt="LeetCode Intelligence" width="540" />
</p>

<h1 align="center">LeetCode Intelligence</h1>

<p align="center">
  <strong>A Think-First <a href="https://agentskills.io/specification">Agent Skill</a> for LeetCode &amp; DSA</strong><br/>
  Diagnoses what you understand, withholds spoilers behind an attempt gate, tracks why you miss problems, schedules SM-2 reviews, and never hands over solution code.
</p>

<p align="center">
  <a href="https://github.com/coderDtri/leetcode-intelligence/actions/workflows/ci.yml"><img src="https://github.com/coderDtri/leetcode-intelligence/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/coderDtri/leetcode-intelligence/releases"><img src="https://img.shields.io/badge/version-4.0.0-blue" alt="Version 4.0.0" /></a>
  <a href="https://agentskills.io/specification"><img src="https://img.shields.io/badge/Agent_Skills-spec-1f6feb" alt="Agent Skills Spec" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> ·
  <a href="#what-changes">What Changes</a> ·
  <a href="#how-a-session-works">How a Session Works</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#verification--evidence">Verification</a>
</p>

---

**From:** *An AI that dumps LeetCode solutions*  
**To:** *An AI that knows what you understand, what you misunderstand, why mistakes happen, and what to practice next.*

Works across **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **GitHub Copilot**, **Antigravity**, **ChatGPT**, **Gemini Gems**, and **Vertex AI** in Python, C++, Java, JavaScript/TypeScript, Go, Rust, and C#.

---

## Quick Start

### 1. Install the Skill

```bash
npx skills add coderDtri/leetcode-intelligence --skill leetcode-intelligence -g -y
```

<details>
<summary>Other install options (Git clone, Windows PowerShell, Web UIs &amp; Release Zip)</summary>

**Clone directly:**
```bash
git clone https://github.com/coderDtri/leetcode-intelligence ~/.agents/skills/leetcode-intelligence
```

**Windows PowerShell (installs into `.agents`, `.claude`, `.codex`, `.gemini`, `.cursor`, and `.copilot`):**
```powershell
git clone https://github.com/coderDtri/leetcode-intelligence
cd leetcode-intelligence
powershell -ExecutionPolicy Bypass -File .\install-leetcode-intelligence.ps1
```

**Web UIs (ChatGPT / Gemini Gems / Claude Projects):**  
Download `leetcode-intelligence-skill-4.0.0.zip` or `lite-prompt.md` from [GitHub Releases](https://github.com/coderDtri/leetcode-intelligence/releases), or copy the standalone prompts from [LEETCODE_INTELLIGENCE_STANDALONE.md](LEETCODE_INTELLIGENCE_STANDALONE.md).

**Platform-specific guides:** See [skills/leetcode-intelligence/INSTALLATION.md](skills/leetcode-intelligence/INSTALLATION.md) for Antigravity, Claude Code, Codex, Cursor, Gemini, ChatGPT, and Vertex AI setup.

</details>

### 2. Start Practicing

Invoke `/leetcode-intelligence` (or `$leetcode-intelligence` in Codex), paste any DSA problem, and answer the coach's first question.

---

## What Changes

| Typical AI Assistant | LeetCode Intelligence |
|---|---|
| Dumps the optimal algorithm and full code on turn 1 | **Think-First Opening Move (`<= 12` lines):** asks what constraints rule out and what brute force costs before naming any pattern |
| Caves when asked for "hint 3" or "just the code" | **Attempt Gate + Graded Hints:** `Observation → Direction → Algorithm → Critical detail`, one level per turn, unlocked only after you show an attempt |
| Moves on when you say "got it" | **Verify Before Praise:** requires a 1-line explain-back or prediction check before raising mastery |
| Forgets why you failed last time | **Diagnostic Memory & SM-2 Review:** tracks pattern depth (`surface → intuitive`), confirmed mistake causes, complexity calibration, and spaced review intervals |
| Overwhelms with wall-of-text explanations | **Staged Multimodal Explain:** starts with one format (default trace table, `<= 25` lines) + prediction check, then expands on request (`+approach`, `+flowchart`, `+diagram`, `+complexity`, `+builtins`, `+animation`, `+video`) |
| Hallucinates problem numbers, links, or test runs | **151 Verified Problems + Guards:** transfer problems come only from a verified map; leak ledger blocks assembly/encoded/injection attacks; contest guard declines live contests |

---

## How a Session Works

```text
You:   [Paste LeetCode 238 — Product of Array Except Self]

Coach: Goal: return an array where output[i] is the product of all elements except nums[i].
       1. Looking at n <= 10^5 and "without division", what time complexity is ruled out?
       2. What would a brute-force solution cost?

You:   O(n^2) is too slow. Brute force multiplies everything except i for each index.

Coach: Right — O(n^2) won't pass. Hint 1 (Observation):
       Everything except nums[i] splits cleanly into two contiguous parts around index i.
       What two quantities could you precompute for each index?
```

If you are stuck after Level 4 + two attempts (or type `reveal`), the coach walks through a similar problem in words (**R1**) or a zero-code trace table (**R2**) — never handing over copy-pasteable solution code.

### Commands That Work Anywhere

| Command | Action |
|---|---|
| `more hint` | Unlock the next hint level (requires an attempt for Level 2+) |
| `reveal` | Step to a worked similar problem in words (R1) or trace table (R2) |
| `dry run` | Trace your pasted code step-by-step to isolate the earliest defect |
| `visualize` | Render a trace table, ASCII/SVG diagram, or interactive HTML player |
| `debrief` | Log confirmed mistake cause and update SM-2 review interval |
| `teach me <pattern>` | Guided drill on any of the 26 patterns in `pattern-graph.json` |
| `review` / `due review` | Practice due SM-2 items or weak patterns with a verified transfer problem |
| `mock interview` | Timed interview simulation with rubric scoring |
| `save state` / `resume from: <block>` | Portable progress snapshot for stateless chats (e.g. Web UIs) |
| `forget` | Wipe local learner memory |

---

## Live Animated Walkthroughs

Full 11-slide interactive presentation & LinkedIn PDF carousel: **[leetcode-intelligence-linkedin.html](leetcode-intelligence-linkedin.html)**

<p align="center">
  <strong>1. Think-First Coaching &amp; Attempt Gate (vs. Typical AI Code Dump)</strong><br/>
  <img src="assets/linkedin-demo-think-first.gif" alt="Think-First Coaching and Attempt Gate Demo" width="760" />
</p>

<details>
<summary>More animated demos: Interactive DSA Visualizer &amp; Diagnostic SM-2 Memory</summary>

<p align="center">
  <strong>2. Zero-Dependency Interactive DSA Step Player (<code>render_visual.py</code>)</strong><br/>
  <img src="assets/linkedin-demo-visualizer.gif" alt="Interactive DSA Visualizer Demo" width="760" />
</p>

<p align="center">
  <strong>3. Confirmed Mistake Logging &amp; SM-2 Spaced Review</strong><br/>
  <img src="assets/linkedin-demo-memory-sm2.gif" alt="Diagnostic Memory and SM-2 Spaced Review Demo" width="760" />
</p>

</details>

---

## Architecture

`leetcode-intelligence` uses **progressive disclosure** so only the instructions needed for the current turn enter context:

```text
User prompt
   │
   ▼
SKILL.md (86 lines: Non-Negotiables + 7-Mode Router)
   ├── quick      ──▶ (no extra file)                 · narrow concept Qs (<= 6 lines)
   ├── coach      ──▶ think-first.md + hint-engine.md · Opening Move, Attempt Gate, R1/R2
   ├── review     ──▶ code-review.md + hint-engine.md · WA/TLE/MLE/RE, dry run, minimal fix
   ├── explain    ──▶ problem-analysis.md + visual-media.md · Staged Explain (<= 25 lines first)
   ├── drill      ──▶ debrief-drill.md + learner-memory.md  · teach me, review, debrief, save state
   ├── mock       ──▶ orchestration.md                · mock interview + rubric score block
   └── integrity  ──▶ integrity.md                    · leak ledger, contest guard, injection defense
```

### Repository Structure

- **[skills/leetcode-intelligence/SKILL.md](skills/leetcode-intelligence/SKILL.md)** & **`references/`** — Core policy, 7-mode router, and 11 focused guides (max 2 loaded per turn).
- **`scripts/` (zero-dependency Python 3.9+ stdlib):**
  - `learner_memory.py` — Tracks language, preferred modalities, pattern depth/ease, and mental anchors.
  - `progress.py` — SM-2 spaced review (`due`), `record-attempt`, confirmed mistake log (`log-mistake`), `stats`, Anki export, and `forget --yes`.
  - `problem_map.py` & `data/` — 151 verified practice problems (`problem-map.json`) and a 26-pattern prerequisite graph (`pattern-graph.json`).
  - `render_visual.py` — Generates offline `.svg` diagrams and interactive `.html` step-by-step walkthrough players.
  - `run_local_test.py` — Timeout-enforced local test runner with a stripped environment for learner code.
- **`adapters/`** — Host wiring for Antigravity, Claude Code, Codex, Cursor, Gemini, ChatGPT, and Vertex AI.
- **`evals/` & `tests/`** — 292 behavioural eval cases (`225` dev, `67` holdout), deterministic anti-leak graders, and 47 unit/integration/mutation tests.

---

## Verification & Evidence

Run the full local verification suite:

```bash
python skills/leetcode-intelligence/scripts/validate_skill.py
python -m unittest discover -s skills/leetcode-intelligence/tests -p "test_*.py" -v
python skills/leetcode-intelligence/scripts/eval_runner.py --provider fixtures --no-write
```

| Check | Status | Scope |
|---|---|---|
| Skill validator (`validate_skill.py`) | **Executed (PASS)** | Budgets, router, data integrity, 35 v3 evals + 292 suite cases, plugin manifests |
| Unit & grader mutation tests | **Executed (47/47 OK)** | Scripts, SM-2 scheduler, migration, security, dev/holdout anti-leak graders |
| Offline fixture eval pipeline | **Executed (292/292 PASS)** | Harness & deterministic graders on project-authored fixture responses |
| Problem map verification (`verify_problem_map.py`) | **Executed (151/151)** | Matching problem numbers and slugs against a public listing (re-checked weekly in CI) |
| Live model API evals & human pilot | **Pending** | Requires API key (`eval_runner.py --provider anthropic`) and learner cohort (`docs/pilot-study-kit.md`) |

Full command logs and honesty ledger: [RESULTS.md](skills/leetcode-intelligence/RESULTS.md) · [PROOF.md](skills/leetcode-intelligence/PROOF.md).

---

## Security & License

- [SECURITY.md](SECURITY.md) — Vulnerability reporting and untrusted-input boundaries.
- [LICENSE](LICENSE) — MIT License.

*LeetCode is a trademark of its owner. This project is independent and is not affiliated with or endorsed by LeetCode.*

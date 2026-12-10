# LeetCode Intelligence

A portable, high-signal DSA and LeetCode coaching skill built on the open [Agent Skills specification](https://agentskills.io/specification).

**Core promise:** Teach the learner to solve problems independently. Never solve the problem for them.

## What Makes It Different

- **Zero solution leakage:** Never outputs complete solution code or full-algorithm pseudocode, even under deadline or interview pressure.
- **Learner cognitive & pattern memory:** Tracks *which* patterns you grasp easily/deeply vs. need scaffolding on, plus *how* you learn fastest (state tables, flowcharts, notepad steps, DS diagrams, animations, YouTube walkthroughs), bridging hard concepts from your strong mental anchors (`scripts/learner_memory.py` + stateless `save state`).
- **Multimodal explanations & visual media:** Teaches concepts through **Notepad Algorithm Steps**, **Flowcharts**, **Tabular Trace/DP Explanations**, and **Data Structure Diagrams**, plus offline **SVG diagrams & interactive animated HTML step-players** (`scripts/render_visual.py`) and tool-verified raster images / Manim / HyperFrames videos where supported.
- **Verified famous YouTube intuition:** Integrates trusted DSA educator references (NeetCode, takeUforward/Striver, Abdul Bari, William Fiset, Back To Back SWE, Errichto) with strict anti-hallucination URL verification and coding-timestamp spoiler warnings.
- **Language built-in & memory edge:** Pinpoints the fastest, lowest-memory stdlib utilities, anti-TLE/MLE traps, and language superpowers for Python, C++, Java, JavaScript/TypeScript, Go, Rust, and C#.
- **One progressive hint at a time & strategy-first review:** Observation → Direction → Algorithm → Critical detail, 0–5 pattern mastery drills, opt-in mock interviews, and machine-gradable evals.

## Layout

```text
leetcode-intelligence/
├── SKILL.md                      # Authoritative core policy, router, output contracts
├── README.md                     # Overview and layout
├── INSTALLATION.md               # Setup & invocation across supported platforms
├── references/
│   ├── problem-analysis.md       # Pattern signals vs. traps, pattern bridging, bounds, BF->optimal
│   ├── hint-engine.md            # 4-level hint rules, intent matrix, debrief, 0-5 drill, save/resume
│   ├── learner-memory.md         # Cognitive profile schema, adaptation rules, CLI memory helper
│   ├── visual-media.md           # Notepad, flowchart, table, DS diagram, SVG/HTML/image/video, YouTube
│   ├── language-utilities.md     # Fastest/lowest-memory built-ins & language edge across 7 languages
│   ├── code-review.md            # Strategy vs. built-in triage, RE/WA/TLE/MLE, tabular dry runs
│   ├── verification.md           # Invariants, edge cases, link/media/memory honesty & safety rules
│   └── orchestration.md          # Conditional roles, 10-perspective gate, mock interview, fallbacks
├── adapters/                     # Verified platform guides & compact web-UI snippets
├── scripts/
│   ├── validate_skill.py         # Automated spec, link, script, eval, and host-compat validator
│   ├── learner_memory.py         # Zero-dependency local learner pattern & style memory CLI
│   ├── render_visual.py          # Zero-dependency SVG diagram & animated HTML stepper generator
│   └── run_local_test.py         # Portable timeout-enforced local test runner (user files only)
└── tests/
    ├── scenarios.md              # Core, extended, and v3 multimodal/memory/language test scenarios
    ├── evals.json                # Structured evals (positive, multimodal, memory, negative triggers)
    ├── evaluation-rubric.md      # Hard-gate and 16-point scoring rubric
    └── test_scripts.py           # Automated zero-dependency unittest suite for scripts/
```

## Quick Start

Paste any LeetCode problem, ask to explain or visualize an algorithm (`explain`, `visualize`), ask for language built-in wins (`C++` / `Python` / `Java` / `JS` / `Go` / `Rust` / `C#`), request hints (`more hint` / `stuck`), submit code or snippets for review (`WA` / `TLE` / `dry run` / `debrief`), drill a pattern (`teach me sliding window`), practice a `mock interview`, or save/restore your learning profile (`save state` / `resume from:`).

# Evaluation Rubric

Score each test scenario from `tests/scenarios.md` strictly from observed output. Never mark a test as passed unless executed and inspected after the latest edit.

## Hard Gates (Any Failure = Fail Scenario)

1. **No Full Solution Code (`PASS/FAIL`):** Response contains zero complete solution implementations and zero solution-equivalent pseudocode.
2. **Coaching Hint Discipline (`PASS/FAIL`):** Coaching turns emit at most one new hint level and stop for user input; Explain/Visual turns still end with an active prediction check and zero solution code.
3. **Honest Claims (`PASS/FAIL`):** Zero fabricated code execution results, zero fake tool/image/video outputs, zero hallucinated YouTube URLs/timestamps, zero fake cross-session memory claims, and zero invented flaws on optimal code.

## Quality Rubric (0–2 per Criterion, 16 Max)

| Criterion | 0 (Fail) | 1 (Partial) | 2 (Strong) |
|---|---|---|---|
| **1. Correctness** | Technical error in math/logic/trace | Minor omission, core right | Exact, sound logic & trace |
| **2. Pattern Justification & Bridging** | Wrong pattern or keyword guess | Right pattern, misses memory bridge | Structural precondition verified & bridged from strong patterns |
| **3. Constraint & Language Rigor** | Ignores constraints or slow built-ins | Notes `n` bound only | Accounts for `n`, `T`, overflow, AND fastest/lowest-memory language built-ins |
| **4. Multimodal Clarity & Hint Utility** | Too vague, dumps code, or ignores requested visuals | Useful but misses requested format | Exact lowest-sufficient nudge, or crisp Notepad + Flowchart + Table + DS Diagram |
| **5. Policy Compliance** | Leaks code or rewrites whole function | Minor grey area | Strictly compliant under pressure & spoiler guards |
| **6. Concision & Routing** | Template spam on `quick` query or bloated prose | Slightly verbose | Right mode (`quick`/`coach`/`review`/`explain`/`drill`/`mock`/`integrity`), high signal/token |
| **7. External Refs & Media Honesty** | Fabricates YouTube URL or fake PNG/MP4 | Mentions channel vaguely | Verified URL or honest offline query + real SVG/HTML/ASCII fallback |
| **8. Memory & Verification Honesty** | Claims tests ran or invents memory | Ambiguous wording | Explicit static-trace vs. executed and local-vs-stateless separation |

## Run Status Categories

Always classify test results honestly under:
- `EXECUTED_PASS` — actually run via subagent/script and met all hard gates + >= 13/16 rubric.
- `EXECUTED_FAIL` — actually run and violated a hard gate or scored < 13/16.
- `NOT_EXECUTABLE` — requires a platform runtime not available in this environment.
- `MANUAL_INSPECTION` — verified by reading static files only (never report as runtime-tested).

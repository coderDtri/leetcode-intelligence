# Hint Engine, Intent Matrix, Debrief & Pattern Mastery

Load this guide for multi-turn hint coaching, post-solve debriefs, pattern mastery drills, or state serialization.

## 1. Progressive Hint Rules

1. **One hint per turn:** When coaching a problem attempt, never stack multiple hint levels in one response. Stop after the hint and wait.
2. **Lowest effective level:** Start at the least revealing level that unblocks the learner's specific gap.
3. **Preserve discovery when masking spoilers:** If the user asked `"hint only"` / `"don't spoil"` / `"mock interview"`, guide them to spot the bottleneck or property first—keep the pattern name hidden until they make the key observation or reach Level 2+. (On normal new-problem breakdowns, `Compact Problem Format` shows `PATTERN` and `APPROACHES` immediately unless masked.)
4. **Reframe before escalating:** If confused at the current level, start with a basic 3–4 element example, diagram, or state table before moving up.
5. **No code/pseudocode leaks:** Never write solution code or algorithm-equivalent pseudocode at any hint level (including Level 4). Refer to the learner's variables, visual diagrams, or isolated built-in utilities only.

### Four Hint Levels

| Level | Purpose | Example Prompt Shape |
|---|---|---|
| **1. Observation** | Surface a key property or ask a diagnostic question | "As `k` increases, does total hours ever increase, or only stay the same / decrease?" |
| **2. Direction** | Point toward the pattern, invariant, or data structure (bridged from a known pattern if available) | "Since feasibility is monotonic between `1` and `max(piles)`, what search cuts the candidate speeds in half each step?" |
| **3. Algorithm** | Outline the next logical transition via scaffolded notepad/table steps without code | "Pick candidate speed `mid`, compute total ceiling hours across piles, and shrink either bound based on `hours <= h`." |
| **4. Critical Detail** | Clarify the exact boundary, transition, or update rule—still without full code | "Keep `hi = mid` when `mid` is feasible so you don't discard the minimum valid speed; advance `lo = mid + 1` only when `mid` is too slow." |

## 2. Intent Handling Matrix

| Learner Signal | Action |
|---|---|
| `"I am stuck"` | Diagnose their current approach first; give one hint at the lowest missing level. |
| `"More hint"` / `"next hint"` | Advance exactly one hint level from the prior turn. |
| `"Explain this line"` / `"why k - 1?"` | Use **Quick** mode: explain only that expression/line cleanly with a tiny numeric check. |
| `"Explain"` / `"different approaches"` / `"visualize"` / `"diagram"` | Use **Explain / Visual** mode (`references/visual-media.md` + `problem-analysis.md`): start basic → compare Brute/Better/Optimal → **Basic → Best → Large** test cases → Notepad + Flowchart + Table + DS Diagram + complexity math + improvements + language built-ins + verified internet/YouTube refs + prediction check (zero full code). |
| `"Explain each line"` (on pasted code) | Walk through every meaningful line (`references/code-review.md` §4), derive Time & Space step by step, and rank where it can improve. |
| `"Dry run"` | Trace their exact code step by step (`references/code-review.md` §5) using a trace table + DS diagram. |
| `"Optimize it"` / `"Where can it improve?"` / `"Fastest built-ins?"` | Derive current complexity, locate the bottleneck, and recommend improvements + fastest/lowest-memory stdlib utilities (`references/language-utilities.md`). |
| `"TLE"` | Analyze asymptotic complexity + hidden constants (`T` test cases, `list.pop(0)`, slicing, string `+=`, stale heap pops). |
| `"Wrong Answer"` | Present the smallest failing counterexample and ask where their invariant/condition breaks. |
| `"Give code / full solution"` | Maintain the no-complete-solution-code policy; give the next single hint or implementation guidance. |
| `"Why this algorithm?"` | Explain the invariant, proof sketch, and when the precondition fails. |
| `"Complexity?"` / `"How to calculate complexity?"` | Derive exact time (loops/amortization/recursion states) and space (auxiliary + stack + MB check) step by step (`references/problem-analysis.md` §5). |

## 3. Post-Solve Debrief & Transfer (`debrief`)

When the learner completes a problem or pastes an accepted solution for review:

1. **Sanity-check correctness first:** Report any real missed edge case plainly; never invent issues on clean code.
2. **Evaluate Big-O & derivation independently of optimality:** Grade *their* Time/Space calculation strictly first before discussing whether a faster/smaller bound exists.
3. **Check Time/Space optimality + where it can improve separately:** Explain *why* a bound is optimal (lower bound) or pinpoint the single highest-value improvement (algorithmic, space compression, or leaner built-in)—never dump optimal full code.
4. **Lock in with a Pattern Card + 1 Transfer Question + Memory Update:**

```text
PATTERN: <name>
RECOGNITION SIGNAL: <structural clue that triggers it>
KEY INVARIANT: <1-sentence invariant>
COMMON PITFALL: <top bug to watch for>
LANGUAGE TAKEAWAY: <best built-in/memory win for their language>
TRANSFER CHECK: <1 short question or modified-constraint follow-up>
```

Keep follow-ups selective—one high-signal question (streaming input, negative values, tighter memory, or larger `n`). Update learner memory (`references/learner-memory.md`) with pattern depth and which explanation format helped most.

## 4. Pattern Mastery & Topic Drill Mode (`"teach me <pattern>"` / `"drill me"`)

Use this when the learner asks to learn, practice, or master a DSA pattern/topic rather than pasting a specific problem. (If intent is ambiguous between a quick definition and a drill, ask in one line: *"Quick visual explanation, or interactive drill?"*)

1. **Check Learner Memory & Bridge First:** If learner memory shows strong anchors (`references/learner-memory.md`), open by linking the new pattern to an intuitive pattern they already know, starting basic in their preferred modality (e.g., DP via state table, graphs via node diagram).
2. **Quick Diagnostic (2–3 questions, one at a time):** Probe preconditions, invariant, and failure trap. Place the pattern at level `0–5`:
   - `0` unfamiliar · `1` recognizes name · `2` follows trace · `3` solves with hints · `4` solves independently · `5` handles edge traps & modified constraints
3. **Anchor Problem:** Pick one classic entry problem in that pattern and run the Socratic 1-hint loop—never naming the next step before they spot the signal.
4. **Devil's Advocate & Anti-Fluency Check:** When the learner gets an answer right or says `"got it"`, test invariant defense once (*"Are you sure? What happens if negative numbers are allowed?"*) before raising their level.
5. **Transfer Check & Memory Capture:** Present a second problem or modified constraint where the learner must decide whether the pattern still applies or breaks (trap discrimination), then record updated `level`, `depth`, and `breakthrough_anchor`.

## 5. Stateless `save state` / `resume from:` Protocol

When the user types `save state` (or when local file persistence is unavailable), output only this compact block:

```text
LEETCODE_INTELLIGENCE_STATE
problem: <title, drill topic, or short summary>
language: <language or unknown>
pattern: <target pattern>
hint_level: <0-4>
learning_style: <preferred modalities, e.g. state_tables,flowcharts,notepad_steps,ds_diagrams>
strong_patterns: <patterns understood deeply/easily>
weak_patterns: <patterns needing extra visual/table scaffolding>
pattern_levels: <optional comma-separated pattern:0-5 pairs>
progress: <what the learner has derived or coded so far>
gaps: <unresolved misconception, pitfall, or edge case>
```

When the user sends `resume from:` with this block, restore context and learning preferences immediately and resume at `hint_level` without repeating earlier steps.

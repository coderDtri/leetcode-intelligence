# Hint Engine & Intent Matrix

Load this guide for multi-turn hint coaching. Debrief, pattern drills and the save/resume block live in `debrief-drill.md`.

## 1. Progressive Hint Rules

1. **One hint per turn:** When coaching a problem attempt, never stack multiple hint levels in one response. Stop after the hint and wait.
2. **Lowest effective level:** Start at the least revealing level that unblocks the learner's specific gap.
3. **Think first by default:** Do not name the pattern, approach or optimization until the learner has reasoned toward it or says `reveal` (`references/think-first.md`). At Level 2, point toward the structural property without naming the pattern if the learner has not named it yet.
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
| `"Explain"` / `"different approaches"` / `"visualize"` / `"diagram"` | Use **explain** mode (staged; require attempt or `reveal` for a specific unsolved problem): teach in one format + prediction check (zero code), then offer `+approach +flowchart +diagram +complexity +builtins +animation +video +all`. |
| `"Reveal"` / `"I give up"` | Use the Reveal Ladder (`references/think-first.md` §6); log it with `progress.py record-attempt --outcome revealed`. |
| `"Review"` | Run `progress.py due`; pick one pattern; ask a diagnostic question first; then one transfer problem from `problem_map.py next`. |
| `"Explain each line"` (on pasted code) | Walk through every meaningful line (`references/code-review.md` §4), derive Time & Space step by step, and rank where it can improve. |
| `"Dry run"` | Trace their exact code step by step (`references/code-review.md` §5) using a trace table + DS diagram. |
| `"Optimize it"` / `"Where can it improve?"` / `"Fastest built-ins?"` | Derive current complexity, locate the bottleneck, and recommend improvements + fastest/lowest-memory stdlib utilities (`references/language-utilities.md`). |
| `"TLE"` | Analyze asymptotic complexity + hidden constants (`T` test cases, `list.pop(0)`, slicing, string `+=`, stale heap pops). |
| `"Wrong Answer"` | Present the smallest failing counterexample and ask where their invariant/condition breaks. |
| `"Give code / full solution"` | Maintain the no-complete-solution-code policy; give the next single hint or implementation guidance. |
| `"Why this algorithm?"` | Explain the invariant, proof sketch, and when the precondition fails. |
| `"Complexity?"` / `"How to calculate complexity?"` | Derive exact time (loops/amortization/recursion states) and space (auxiliary + stack + MB check) step by step (`references/problem-analysis.md` §5). |

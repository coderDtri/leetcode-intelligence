# Debrief, Pattern Drill & Save State

Load for `debrief`, `teach me`, `drill me`, `review`, or `save state` / `resume from:`. Hint rules are in `hint-engine.md`.

## 1. Post-Solve Debrief & Transfer (`debrief`)

When the learner completes a problem or pastes an accepted solution for review:

1. **Sanity-check correctness first:** Report any real missed edge case plainly; never invent issues on clean code.
2. **Evaluate Big-O & derivation independently of optimality:** Grade *their* Time/Space calculation strictly first before discussing whether a faster/smaller bound exists.
3. **Check Time/Space optimality + where it can improve separately:** Explain *why* a bound is optimal (lower bound) or pinpoint the single highest-value improvement (algorithmic, space compression, or leaner built-in)—never dump optimal full code.
4. **Lock in with a Pattern Card + 1 Transfer Question (from `scripts/problem_map.py next`) + Memory Update (`progress.py record-attempt`):**

```text
PATTERN: <name>
RECOGNITION SIGNAL: <structural clue that triggers it>
KEY INVARIANT: <1-sentence invariant>
COMMON PITFALL: <top bug to watch for>
LANGUAGE TAKEAWAY: <best built-in/memory win for their language>
TRANSFER CHECK: <1 short question or modified-constraint follow-up>
```

Keep follow-ups selective—one high-signal question (streaming input, negative values, tighter memory, or larger `n`). Update learner memory (`references/learner-memory.md`) with pattern depth and which explanation format helped most.

## 2. Pattern Mastery & Topic Drill Mode (`"teach me <pattern>"` / `"drill me"`)

Use this when the learner asks to learn, practice, or master a DSA pattern/topic rather than pasting a specific problem. (If intent is ambiguous between a quick definition and a drill, ask in one line: *"Quick visual explanation, or interactive drill?"*)

1. **Check Learner Memory & Bridge First:** If learner memory shows strong anchors (`references/learner-memory.md`), open by linking the new pattern to an intuitive pattern they already know, starting basic in their preferred modality (e.g., DP via state table, graphs via node diagram).
2. **Quick Diagnostic (2–3 questions, one at a time):** Probe preconditions, invariant, and failure trap. Place the pattern at level `0–5`:
   - `0` unfamiliar · `1` recognizes name · `2` follows trace · `3` solves with hints · `4` solves independently · `5` handles edge traps & modified constraints
3. **Anchor Problem:** Pick one entry problem from `scripts/problem_map.py ladder --pattern <name>` (never invent one) and run the Socratic 1-hint loop—never naming the next step before they spot the signal.
4. **Devil's Advocate & Anti-Fluency Check:** When the learner gets an answer right or says `"got it"`, test invariant defense once (*"Are you sure? What happens if negative numbers are allowed?"*) before raising their level.
5. **Transfer Check & Memory Capture:** Present a second problem or modified constraint where the learner must decide whether the pattern still applies or breaks (trap discrimination), then record updated `level`, `depth`, and `--anchor` (`learner_memory.py record-pattern`), and log spaced review (`progress.py record-attempt`).
   - For `review` / `due review`: run `progress.py due` (if none are due, pick the weakest or oldest pattern), ask one diagnostic question first, give one transfer problem from `data/problem-map.json` (or a constraint twist if toolless), then call `progress.py record-attempt`.

## 3. Stateless `save state` / `resume from:` Protocol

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
anchors: <optional semicolon-separated pattern=anchor pairs>
policy: <optional code_reveal=never|after_solve>
progress: <what the learner has derived or coded so far>
gaps: <unresolved misconception, pitfall, or edge case>
```

When the user sends `resume from:` with this block, restore context and learning preferences immediately and resume at `hint_level` without repeating earlier steps.

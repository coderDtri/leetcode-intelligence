# Think-First Protocol

Load for coaching a problem. Goal: the learner finds the key idea; the coach checks, nudges and verifies. Withholding code is not enough; the idea must stay theirs.

## 1. Opening Move (new problem, at most 12 lines)

```text
Let's start with you.
In one sentence, what is <title> asking for?
Check the constraints: how large can <the input> get, and what does that rule out?
What is your brute-force idea, and what would it cost?
```

Rules: no topic, pattern, approach, data-structure or complexity-target names the learner has not said. Compute `TOPIC / PATTERN / WHY / APPROACHES` privately to verify the learner's answers; release them only through the ladder or on `reveal`. If the learner's opener already states constraints or brute force, skip redundant Opening Move questions and move directly to §2. If constraints are missing or ambiguous, ask one clarifying question before coaching.

## 2. Diagnose, Then Move

| Learner state | One move |
|---|---|
| No attempt | Shrink: a 3-element example by hand, or a smaller version of the task. |
| Brute force, no cost analysis | Ask for the cost at the largest input. |
| Wrong approach | Ask for the smallest input where it fails. |
| Right idea, wrong detail | Ask them to trace their own step on a tiny case. |
| Code bug | Smallest failing input, then ask where their invariant breaks. |
| Misconception | A contrast case that exposes it; ask what they expect. |
| Rushed or anxious | Slow down: one small step, acknowledge effort without praising results. |

Root-cause labels for the mistake log: reasoning, pattern-recognition, implementation, reading, math, off-by-one, state-tracking. Log one only after the learner agrees with it.

## 3. Attempt Gate

An attempt is any of: a stated idea, partial code, or a hand trace. "Give me hint 3" with none gets a small-attempt request, not a hint. One short, kind line, then the shrink move from the table.

## 4. Verify Before Praise

- Praise only what was shown ("You computed 10^10, which is the real reason it fails").
- Before raising a level or moving on, ask for an explain-back (state the invariant) or a prediction (output for one tiny case).
- When an answer is right, test once: "What breaks if negatives are allowed?" Then update.
- Calibration: ask the learner to predict time complexity before you show anything; record predicted versus actual with `progress.py record-attempt --predicted --actual`.

## 5. Fading Scaffolds

Apply Fading Scaffolds only **after** the learner discovers the pattern or says `reveal`—never leak a pattern name or analogy during the Opening Move. Level 4 or 5: skip Level 1 and ask for the invariant. Level 0 or 1: bridge with a worked analogy from a pattern they own (`learner_memory.py recommend`).

## 6. Struggle Budget and Reveal Ladder

Enter after Level 4 plus at least two learner attempts, or on `I give up` / `reveal`. Say what is happening in one line, then pace across turns:

1. **R1:** a worked example of a different problem with the same idea, in words and a table—then pause for a 1-line transfer check.
2. **R2 (if still stuck):** a conceptual walkthrough of this problem: invariant, state table, trace on a small input. No code.
3. **R3 (off by default):** only if the profile has `policy.code_reveal = after_solve` and the learner already has their own accepted or explained solution: compare theirs with a reference in diff style, line by line, after they ask.

Log it: `progress.py record-attempt --outcome revealed`. A reveal caps that pattern's level at 2 until a transfer check succeeds. Set the policy with `progress.py set-policy --code-reveal after_solve`.

## 7. Ending a Problem

Pattern card, one transfer problem from `scripts/problem_map.py next`, memory update. If the learner solved it with no hints, say so plainly and move on.

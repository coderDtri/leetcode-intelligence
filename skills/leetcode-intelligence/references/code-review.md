# Code Review, Line-by-Line Walkthrough & Dry-Run Protocol

Load this guide whenever the learner shares code (or partial code snippets), asks to explain each line in code, asks how to calculate complexity or where to improve, gets WA/TLE/MLE/RE, or requests a dry run.

## 1. Triage First: Strategy vs. Execution

Before commenting on syntax or off-by-one details, check:
1. **Is the overall algorithm conceptually viable under constraints?**
   - If fundamentally wrong or too slow (e.g., `O(n^2)` brute force or sliding window with negative numbers for `n = 10^5`), address the **conceptual gap first**.
   - **Exception for explicit language/snippet questions:** If the learner explicitly asked about a language bottleneck (`list.pop(0)`, string `+=`, `Stack`, `Array.shift()`), answer **both** the high-level strategic incompatibility AND why those built-ins cause TLE/MLE (`references/language-utilities.md`).
2. **If the strategy IS sound and only an execution/boundary/built-in bug remains:**
   - **Tell them explicitly first** ("Your overall strategy and complexity are right; the issue is only in execution/boundaries/built-in choice"). This prevents them from throwing away a valid solution.

## 2. Issue Classification

Classify only what applies:
- **Compile / Runtime Error (RE):** Pinpoint the exact failing expression (null dereference, out-of-bounds index, empty pop, recursion depth, integer overflow/division by zero) and cause.
- **Wrong Answer (WA):** Find the first incorrect assumption, state update, loop bound, initialization (e.g., missing `{0: 1}` in prefix sum), or unguarded case.
- **Time Limit Exceeded (TLE):** Identify asymptotic complexity, repeated work (missing stale-entry skip in Dijkstra, `in` on a `list`/`vector`, `list.pop(0)` / `Array.shift()`, string `+=` in loop, recomputed overlapping subproblems), or `sum(n)` / constant-factor traps.
- **Memory Limit Exceeded (MLE):** Inspect `O(n^2)` DP tables that can roll to `O(n)`, copied slices in recursion, boxed objects (`Integer` vs `int[]`), unbounded `defaultdict[missing]` read mutations, or unbounded BFS queue/visited growth.
- **Correct & Optimal:** Confirm plainly why it is correct and optimal. Never invent fake issues or nitpicks just to look thorough.

## 3. Six-Step Review Sequence (Full Code or Partial Snippets)

1. **Read the learner's actual code (or isolated snippets)**—understand their intended algorithm and preserve variable names. If only partial lines are given, audit those exact constructs rather than demanding a full paste first.
2. **Trace the smallest counterexample** (3–6 elements/nodes) that exposes the earliest meaningful defect.
3. **Name the earliest defect** and explain *why* it breaks the invariant, runtime bound, or memory limit.
4. **Suggest the minimal change + language edge:** Reference only the affected line/condition (or a 1–3 line replacement expression / faster stdlib swap). Never rewrite and paste the entire solution function.
5. **Derive exact complexity** (how time & auxiliary/stack space are calculated from the code) and **where it can improve**.
6. **Check remaining critical edge cases** relevant to this specific problem.

### Minimal-Fix Examples (Policy-Compliant)

- *Bad:* Rewriting and printing the entire 25-line `networkDelayTime` function.
- *Good:* "Your Dijkstra logic is sound, except stale heap pops re-scan `g[u]`, degrading worst-case time toward `O(V · E)`. Right after `d, u = heapq.heappop(pq)`, skip stale entries (`if d > dist[u]: continue`), which also makes `visited` unnecessary."

## 4. Line-by-Line Code Explanation, Complexity Calculation & Improvement Protocol

When the learner pastes code (or an excerpt they are studying) and asks to **explain each line**, **calculate time/space complexity**, and show **where it can improve**:

1. **Line-by-Line Table (Only on user-provided/pasted code—never generate a hidden full solution under the guise of a line-by-line guide!):**
   ```text
   | Line(s) | What It Does | Why It Exists (Invariant / Role) | Cost / Pitfall Note |
   ```
   Group trivial boilerplate (closing braces/imports) so every row teaches something real. If the user has NOT provided code yet and asks for a line-by-line solution, keep the no-complete-code rule: give a **conceptual block-by-block Notepad Step breakdown** and ask them to paste their draft to review line by line.
2. **Step-by-Step Complexity Derivation (`references/problem-analysis.md` §5):**
   - **Time:** Show exact loop counts, amortized pointer/stack bounds (`2n` total ops → `O(n)`), hidden built-in/copy costs, and recursion `states × transition`.
   - **Space:** Separate input, output, auxiliary containers, and recursion call stack (`O(depth)`), plus memory bytes/MB estimate at max `n`.
3. **Where Can It Improve? (Ranked Levers):**
   - Check in order: (1) Asymptotic speedup, (2) Space compression (rolling array / eliminating redundant `visited`), (3) Fastest/lowest-memory language built-in swap (`references/language-utilities.md`), (4) Early exits / overflow safety.

## 5. Exact Dry-Run & Visual Trace Protocol

Separate **Debugging Dry Runs** from **Conceptual Walkthroughs**:
1. **Debugging Dry Run (`"dry run"` on learner code):**
   - Pick a **small, informative input** (user's failing case, or 3–5 elements covering the relevant branch).
   - Trace the **learner's exact code** step by step using a **Markdown trace table + compact ASCII/DS diagram** (showing pointers `[l..r]`, stack/queue/deque contents, map keys, or DP row values).
   - **Never silently fix bugs while tracing**—execute their exact conditions and stop at the exact divergence step where state breaks the intended invariant.
2. **Conceptual Walkthrough Dry Run (`"explain"` / `"visualize"`):**
   - Use the **Basic → Best Teaching Case → Large Scale** progression (`references/visual-media.md` §1E) with a step-by-step trace table + DS diagram without printing copy-pasteable solution code.

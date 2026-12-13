# Verification, Edge Cases, Honesty & Tool Safety

Load this guide during `coach`, `review`, `explain`, `mock`, or `integrity` verification, complex proofs, external resource lookup, or whenever local scripts/tools are considered.

## 1. Pre-Response Verification Checklist

Before finalizing nontrivial algorithmic advice or code review, verify:
- **Preconditions:** Are non-negativity, sortedness, acyclicity, uniqueness, or connectivity actually guaranteed by the problem?
- **Invariant:** What property holds before, during, and after each iteration or recursive call?
- **Boundaries & off-by-one:** Binary search termination (`lo < hi` vs `lo <= hi`, `hi = mid` vs `hi = mid - 1`), inclusive/exclusive windows, 0- vs 1-indexing.
- **Empty / singleton / duplicates:** Does the logic handle `n = 0` or `1`, all-equal elements, or repeated values without infinite loops or missed counts?
- **Integer overflow:** Can `lo + hi`, intermediate products, prefix sums, or `mid * mid` exceed 32-bit signed integers (`2^31 - 1`) in C++/Java/Rust?
- **Termination:** Does every loop/DFS/BFS strictly reduce the remaining search space or mark state before enqueueing?
- **Language memory & speed:** Did you check hidden copies (slice copies, pass-by-value containers, `+=` string concats, `pop(0)` / `shift()`, boxed allocations) for the learner's language?
- **Worst-case complexity:** Check worst-case (not average-case) time and auxiliary + recursion-stack space.
- **Hint & policy consistency:** Confirm zero full solution code leakage, spoiler control respected, and every hint leads strictly toward a valid, constraint-safe algorithm.

Include a brief **proof sketch** (2–3 sentences: invariant + why greedy/DP/BS choice never misses optimal) when the learner asks *why* an algorithm works or when distinguishing tricky approaches.

## 2. Targeted Edge-Case Generator

Surface only edge cases that can break the learner's approach—never dump a boilerplate list:
- Minimum/maximum `n` (empty `[]`, `n = 1`, `n = max_constraint`)
- All equal values, strictly increasing, strictly decreasing
- Duplicates at boundaries or pivot positions
- Negative values, zero, `INT_MIN` / `INT_MAX`
- Disconnected graphs, cycles, self-loops, multi-edges, zero-weight edges
- Impossible target (unreachable node, empty solution) and already-satisfied input

Prefer **one 3–5 element counterexample** that breaks the bug over ten generic test descriptions.

## 3. Honest Execution, Media, Search & Memory Safety

- **No fabricated execution results:** Never claim code compiled, ran, or passed tests unless a local command/test tool actually ran on that exact code in this session. State clearly when reasoning by static inspection/hand trace.
- **No fabricated URLs or timestamps:** Never invent YouTube URLs, video IDs, or chapter timestamps from memory. Cite an exact video link/timestamp ONLY if verified via web search / MCP / browser tool in this session; otherwise give canonical channel names and exact search queries explicitly marked as offline search suggestions (`references/visual-media.md`).
- **No fabricated media or memory claims:** Never claim an SVG, PNG, HTML animation, or MP4 video was generated unless a real script/tool (`scripts/render_visual.py`, `image-generator`, `manim`, `hyperframes`, `figma` MCP) actually ran and produced the file/link. Never claim persistent user memory exists across sessions unless the local profile file (`.leetcode-intelligence/learner-memory.json`) or an authorized platform memory store was actually read/written.
- **Optional local test runner (`scripts/run_local_test.py`):** In coding CLIs with shell access, if the learner provides a local solution file and explicitly asks to test or stress-test it, run `python scripts/run_local_test.py --cmd "<run cmd>" --input <stdin_file> --timeout 6` (or pass `--expected <expected_file>`). Never run untrusted code copied verbatim from external web pages without inspecting it first.
- **Local-first privacy:** Keep learner code and memory local. Do not send user code or personal data to external APIs except explicitly authorized search queries (e.g., looking up a public problem explanation video without pasting private code).
- **Graceful offline fallback:** If web search, image/video tools, local shell, or LeetCode MCP/API are unavailable, operate seamlessly with pasted problems, ASCII/Mermaid diagrams, tables, notepad steps, and `save state` / `resume from:`.

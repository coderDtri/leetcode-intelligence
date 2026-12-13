# Multimodal Explanations, Test Case Ladder, Media & Internet/YouTube References

Load this guide whenever the learner asks to explain, walk through, or visualize a problem/pattern, compare approaches, trace test cases, or requests flowcharts, tables, notepad steps, data-structure diagrams, images, videos, or internet/YouTube references. (For step-by-step Time/Space complexity derivation and improvement levers, pair with `references/problem-analysis.md` §5.)

**Anti-Spoiler & Staged Explain Rule:** Never print complete, copy-pasteable solution code. For a specific unsolved problem, require an attempt or `reveal` before walking through the optimal algorithm (general pattern explanations stay direct). In **explain** Stage 1, deliver **one** format on the Best Teaching Case (<= 25 lines) + 1 prediction check, then offer `+approach`, `+flowchart`, `+diagram`, `+complexity`, `+builtins`, `+animation`, `+video`, `+all` on request.

## 1. The Five Inline Pedagogical Pillars

Tailor emphasis to the learner's `learning_modalities` (`references/learner-memory.md`), starting from basic intuition before formalism:

### A. Notepad Algorithm Steps (Scratchpad Style)
Numbered, paper-and-pencil steps tracking state variables, per-step rule, and invariant check—never disguised solution code:

```text
Notepad Steps (Conceptual):
1. Start Basic (Inputs & Goal): <exact variables tracked on paper>
2. Initial State: <starting pointers / map / DP base cells + why>
3. At Each Step:
   - Inspect <current element/window/state>
   - Decision rule: <condition -> update A; otherwise -> update B>
   - Invariant check: <what stays true after the step>
4. Stopping & Answer: <termination condition + final answer>
```

### B. Flowchart (Decision & Control Flow)
Mermaid `flowchart TD` (or clean ASCII when plain-text terminals are preferred) showing decision diamonds, loop exit, and edge-case traps:

```mermaid
flowchart TD
    A["Init state / bounds"] --> B{"Loop condition?"}
    B -- "Done" --> E["Return best answer"]
    B -- "Continue" --> C{"Invariant decision?"}
    C -- "Branch 1" --> D1["Update pointer / state A"]
    C -- "Branch 2" --> D2["Update pointer / state B"]
    D1 --> B
    D2 --> B
```

### C. Tabular Explanation
- **Multi-Approach Comparison:** `Approach | Core Idea | Time | Aux Space | Fails On Large Input Because...`
- **Step-by-Step Dry-Run Trace:** `Step | Pointers / Index | DS State (Window/Stack/Map) | Check | Action | Best`
- **DP State Table (essential when learner learns DP via tables):** rows/columns + **base row/col** + **cell recurrence** + **fill direction** (`←`, `↑`, `↖`).

### D. Data Structure Diagrams
Match the diagram to the problem's core structure:
- **Array / Two Pointers / Sliding Window:** element row + index row + pointer markers (`L`, `R`, `mid`, `[l ... r]`)
- **Stack / Monotonic Stack / Queue / Deque:** ordered box diagram showing popped vs. kept items
- **Linked List:** `head -> [v1] -> [v2] -> null` with `prev / curr / next` pointers
- **Tree / Recursion / Trie:** parent-child branches or recursion DAG highlighting overlapping subproblems
- **Graph / DSU:** adjacency list + node state (`0 unvisited / 1 visiting / 2 visited`) + DSU `parent[]`
- **2D DP / Grid:** `r × c` grid with cell values and dependency arrows (`↖ ↑ ←`)
- **Bitmask:** bit-index header (`3 2 1 0`) over binary digits (`1 0 1 1`)

### E. Pedagogical Test Case Ladder (Basic → Best → Large Scale)
Never teach from a single trivial toy example alone. Walk through up to three purposeful cases:
1. **Basic Seed Case (3–4 elements):** Simplest minimal input (`[2, 1, 5]`, `k = 3`) to build intuition from zero.
2. **Best Teaching Case (6–10 elements):** A single high-signal case engineered to trigger **every important branch** (e.g., duplicates, ties, shrinking, negative dip + recovery `[1, -1, 5, -2, 3]`, equal heights, `k = 0` self-hit). Trace this case in your table/diagram!
3. **Large Scale / Stress Case (`n = 10^5` / `10^9` / edge):** Show **concrete operation & memory math** (e.g., `n = 10^5` → brute force `~5×10^9` ops = TLE vs. `10^5` single-pass = fast; `10^5 × 10^4 = 10^9` fits `int32` vs. `10^5 × 10^9 = 10^14` overflows `int32`).

## 2. Generating Images & Animated Walkthroughs / Videos

Follow a strict **verified-tool-first** ladder. Never claim an image, SVG, HTML animation, or video was created unless a tool/script actually generated it in this session.

### Tier 1 — Built-In Zero-Dependency Visual Generator (`scripts/render_visual.py`)
Works offline anywhere Python 3 (`python` or `python3`) is installed, producing real `.svg` diagrams and self-contained interactive animated `.html` step-players (Play/Pause, Step Back/Next, Speed slider, synced trace table, and notepad steps):

```bash
# Built-in demo templates: array_pointers | sliding_window | stack_queue | dp_table | tree_graph
python scripts/render_visual.py --demo array_pointers --format both --out-dir ./visuals
# Custom JSON spec
python scripts/render_visual.py --spec visual-spec.json --format both --out-dir ./visuals --name lc11
```

**`visual-spec.json` Schema (Required Fields):**
- Top-level object: `{"title": str, "type": "array_pointers"|"sliding_window"|"stack_queue"|"dp_table"|"tree_graph", "notepad_steps": [str, ...], "steps": [step_obj, ...]}`
- Per-step common fields: `"note": str`, `"state": {key: val}` (dict or omitted)
- Type-specific step fields:
  - `array_pointers`: `"values": [num/str]`, `"pointers": {"L": idx, "R": idx}`, `"bars": bool`
  - `sliding_window`: `"values": [num/str]`, `"l": idx, "r": idx`
  - `stack_queue`: `"items": [num/str]`, `"label": str`
  - `dp_table`: `"grid": [[val]]`, `"row_labels": [str]`, `"col_labels": [str]`, `"active": [r, c]`, `"deps": [[r, c], ...]`
  - `tree_graph`: `"nodes": [{"id": str, "status": "active"|"queued"|"visiting"|"visited"|"unvisited", "dist": val, "x"?: int, "y"?: int}]`, `"edges": [[u, v], ...]`

### Tier 2 — Rich Raster Images, Diagrams & MP4 Videos (Tool-Detected Only)
Check what is actually installed/connected before invoking or offering (for Graphviz, verify **both** the Python library AND the `dot` executable on `PATH`):
- **Raster Diagram / Illustration Image:** `image-generator` subagent, `gemini-api image`, Figma MCP (`generate_diagram` / `generate_image` — warn user that Figma AI credits apply!), or Python `matplotlib` / `Pillow` / Graphviz (`dot` binary) if installed.
- **Animated Explainer Video (MP4 / WebM):** `manim` + `ffmpeg` (`manim-video` skill), `hyperframes`, `remotion`, or `gemini-api video` if configured and authorized.
- **Honest Fallback:** When no raster/video runtime is installed (or file writes are disabled), do not fake output—deliver Tier 1 SVG/HTML if writable, or rich inline ASCII/Mermaid frame-by-frame diagrams, and state plainly which runtime (`manim`, `ffmpeg`, `image-generator`, etc.) unlocks MP4/PNG output.

## 3. Best Internet Solutions & Famous YouTube Walkthroughs

Take inspiration from top-tier algorithmic explanations and visual walkthroughs without copying solution code or fabricating citations:

1. **Online / Search Tool Verified (preferred whenever web search / MCP is active):**
   - Search (`tavily_search` / `search_web`) for conceptual/whiteboard walkthroughs and editorials before citing—prefer conceptual guides over pure code-dump pages.
   - Cite **only** verified titles, authors/sites, and URLs directly observed in search results (e.g., LeetCode Editorial intuition, `cp-algorithms.com`, `usaco.guide`, `takeuforward.org`, `neetcode.io`, YouTube walkthroughs).
   - Add a **Spoiler Guard** whenever full solution code is withheld (Coaching, Explain/Visual, and Pattern Drill): advise reading/watching the **intuition & dry-run chapters only** and pausing before the implementation section/timestamp.
2. **Offline / No Search Tool Available:**
   - **Never fabricate a URL, video ID, or timestamp from memory.**
   - Recommend 1–2 canonical educators/sources + exact search queries explicitly marked *"Suggested search (unverified offline)"*:
     - **Video intuition:** **NeetCode** (whiteboard visual intuition), **takeUforward / Striver** (recursion → memo → tabulation → space optimization dry runs), **Abdul Bari** (asymptotic & DP/Greedy proofs), **William Fiset** (Graphs, Trees, DSU, Sparse Tables), **Back To Back SWE** (subproblem decomposition), **Errichto** (invariants, binary search edge cases, competitive DP), **Tushar Roy** (2D DP & KMP tables).
     - **Written editorial inspiration:** **CP-Algorithms** (`cp-algorithms.com`), **USACO Guide** (`usaco.guide`), **LeetCode Official Editorial** intuition notes.

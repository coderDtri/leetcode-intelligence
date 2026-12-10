# Problem Analysis, Multi-Approach Comparison & Complexity Math

Load this guide for new problems, unfamiliar problems, comparing approaches, deriving time/space complexity, identifying improvement levers, or pattern bridging.

## 1. Decode Before Classifying (Start From Basic Intuition)

Extract only what changes the algorithm—and anchor beginners/visual learners with a plain-English mental picture first before introducing formal pattern jargon:
- **Objective & output:** count, boolean feasibility, extrema, shortest path, lexicographic order, or actual reconstruction.
- **Input topology:** array/subarray vs. subsequence, sorted vs. unsorted, duplicates, negative/zero values, directed vs. undirected, cyclic vs. DAG, weighted vs. unweighted.
- **Implicit properties:** monotonicity, symmetry, prefix invertibility, bounded alphabet/values, parity, graph bipartiteness.

Do not mechanically restate the problem prompt. State uncertainty explicitly when multiple interpretations exist.

## 2. Evidence-Based Pattern Signals vs. Traps

Never classify by keywords alone. Verify the structural precondition before committing to a pattern.

| Pattern | Structural Precondition | Common Trap (Do NOT Use When...) |
|---|---|---|
| **Sliding Window** | Contiguous range + monotonic expand/shrink validity (e.g., all non-negative sums, bounded distinct counts) | **Negative numbers** in sum targets → use Prefix Sum + HashMap (`k` target) or Monotonic Deque (prefix sums). |
| **Prefix Sum + HashMap** | Contiguous subarray sum / XOR / remainder queries where prefix invertibility (`P[j] - P[i] = k`) holds even with negatives/zeros | Missing `{0: 1}` empty-prefix initialization, inserting `P[j]` before querying `P[j] - k` (breaks `k = 0`), or forgetting `((sum % m) + m) % m` on negative mods in C++/Java. |
| **Two Pointers** | Sorted/partitioned order or two monotonic indices where discarding one side never loses optimum | Unsorted pair/triplet with index preservation needed → HashMap or sort copies with original indices. |
| **Binary Search on Answer** | Predicate `ok(x)` is monotonic (`FFF...TTT` or `TTT...FFF`) over an explicit bounded range | Feasibility is non-monotonic (local optima exist) → ternary search / DP / greedy / graph search. |
| **Greedy** | Local choice provably leaves an optimal subproblem (exchange argument or stays-ahead proof) | Counterexample exists on 3–4 elements (e.g., coin change with arbitrary denominations) → DP. |
| **BFS / 0-1 BFS** | Unweighted shortest path (`O(V+E)`), or weights ∈ `{0, 1}` (deque) | Positive arbitrary weights → Dijkstra; negative weights → Bellman-Ford / SPFA. |
| **Dijkstra** | Shortest path with **non-negative** weights; relax only non-stale heap pops (`d == dist[u]`) | Negative edge weights break greedy settlement property → Bellman-Ford. |
| **Topological Sort** | Directed dependencies, acyclic prerequisite order (Kahn's indegree BFS or 3-state DFS) | Undirected graph → use parent-tracked DFS or Union-Find instead. |
| **Union-Find (DSU)** | Dynamic connectivity, Kruskal MST, offline edge merging | Directed reachability or dynamic deletions without rollback → graph traversal / offline reverse queries. |
| **Monotonic Stack / Queue** | Next/previous greater/smaller element, histogram span, sliding-window min/max | Arbitrary k-th order queries in dynamic window → two heaps / balanced BST / Fenwick. |
| **Dynamic Programming** | Overlapping subproblems + optimal substructure (or DAG over state space) | State depends on non-compact path history when size ≤ 20 → bitmask DP or backtracking. |
| **Backtracking** | Need all/valid configurations, small branching/depth, reversible state choices | Pure count or optimal value with overlapping states → memoize / convert to DP. |

## 3. Constraint-to-Complexity Reality Check

Treat constraints as algorithmic evidence, accounting for **total operations across `T` test cases**, **hidden inner loops** (string copies, slicing, hashing long keys), **language constants**, and **memory limits**:

| Typical Dominant Bound | Plausible Complexity Classes | Hidden Cost & Limit Checks |
|---|---|---|
| `n ≤ 12` | `O(n!)`, `O(2^n · n)` | Watch recursion overhead; pruning still matters. |
| `n ≤ 20` | `O(2^n)`, `O(n · 2^n)` (bitmask DP) | `2^20 ≈ 10^6`; check memory for `2^n · n` tables. |
| `n ≤ 100` | `O(n^3)` (Floyd-Warshall, interval DP) | Safe if `T = 1`; with `T = 10^3`, `O(n^3)` times out. |
| `n ≤ 2,000` | `O(n^2)` | Watch `n^2` string concatenation or `O(n^2)` space (`4M` ints ≈ 16 MB, `4M` big objects may MLE). |
| `n ≤ 10^5` | `O(n log n)`, `O(n)` | `O(n^2)` TLEs; check `sum(n)` across test cases; watch `10^9` products overflowing 32-bit `int`. |
| `n ≤ 10^6+` | `O(n)` or `O(log n)` | Avoid heavy per-element heap/tree overhead when linear pass or counting works. |
| `n ≤ 10^9+` | `O(log n)`, `O(sqrt(n))`, `O(1)` math | Matrix exponentiation, binary search on answer, modular arithmetic. |

Never declare a complexity "always accepted" from `n` alone when `T`, memory, or constant factors are unspecified.

## 4. Multi-Approach Comparison & Basic-to-Optimal Progression

When explaining a problem effectively (omit if user asked a narrow micro-question), present **2–3 meaningful approaches** cleanly in a table (`Basic / Brute Force → Better / Alternative → Optimal`) and show *why* each transition happens:

| Stage | Question to Answer |
|---|---|
| **1. Basic (Brute Force)** | What is the simplest obviously-correct approach starting from first principles? What fails on large `n`? |
| **2. Better / Alternative** | Can sorting (`O(n log n)`), memoization, or a tree/heap trade space or preprocessing to remove an inner loop? Compare paradigms (e.g., Top-Down Memo vs. Bottom-Up Table; HashMap vs. Two Pointers). |
| **3. Optimal** | What **information reuse** (store / order / skip / compress) hits the information-theoretic lower bound (e.g., `Ω(n)` scan or `Ω(n log n)` comparison)? |

## 5. How to Calculate Time & Space Complexity (And Where to Improve)

Whenever explaining an algorithm or reviewing user code, explicitly **derive** the complexity instead of stating Big-O by magic:

### Time Complexity Calculation Checklist
1. **Count total work per loop / pointer (Amortized Analysis):** For Sliding Window or Monotonic Stack (`while` nested inside `for`), count how many times each pointer/element can move across the **entire run** (`l` moves ≤ `n`, `r` moves ≤ `n` → `2n = O(n)`, NOT `O(n^2)`).
2. **Multiply recursion states × work per state:** Unmemoized recursion = `O(branching^depth)`; Memoized/DP = `(# distinct reachable states) × (transition loop cost per state)`.
3. **Add hidden stdlib & copy costs:** Sorting (`O(n log n)`), slicing `arr[l:r]` (`O(r - l)`), string `+=` inside loop (`O(n^2)`), `list.pop(0)` / `Array.shift()` (`O(n)` per pop), hashing/comparing strings of length `L` (`O(L)`), heap push/pop (`O(log heap_size)`).
4. **Scale by `T` test cases** and graph bounds (`O(V + E)` or `O((V + E) log V)`).

### Space Complexity Calculation Checklist
1. **Separate Input vs. Output vs. Auxiliary Space:** Input size is excluded (unless copied!); clarify whether output buffer counts toward auxiliary space (`O(1)` extra vs `O(n)` output).
2. **Count Auxiliary Containers:** HashMaps, DP tables (`R × C` ints vs. `1D` rolling array), BFS queues, visited arrays.
3. **Include Recursion Call Stack:** DFS/recursion uses `O(depth)` stack frames (`O(n)` worst-case skewed tree/path).
4. **Estimate concrete memory on large `n`:** e.g., `n = 10^5` `int32` ≈ 0.4 MB, `n = 2000` 2D `int32` grid ≈ 16 MB, whereas `10^5` boxed objects/tuples can multiply memory severalfold.

### Where Can We Improve? (4 Optimization Levers)
1. **Algorithmic Class:** Replace repeated linear scans with HashMap/prefix/binary search/monotonic structure (`O(n^2) → O(n log n) → O(n)`).
2. **Space Compression:** Roll 2D DP `dp[r][c]` to 1D `dp[c]` or two scalars (`O(n^2) → O(n) → O(1)`); replace `visited` + `dist` in Dijkstra with `if d > dist[u]: continue`.
3. **Language Built-in & Constant-Factor Edge:** Swap slow/heavy primitives (`list.pop(0)` → `deque.popleft()`, `LinkedList` → `ArrayDeque`, `vector::reserve`, `std::bitset`, `Int32Array`, pass indices instead of slicing).
4. **Early Exit & Pruning:** Stop once target is found, bound search range (`[max(piles), sum(piles)]`), or skip impossible branches early.

## 6. Bridging From Mastered Patterns (Learner-Memory Transfer)

When learner memory (`references/learner-memory.md`) identifies patterns the user already grasps deeply, map the new problem onto their mental anchor and name **only what shifts**:

| Learner's Strong Pattern | Target Pattern | Exact Bridge ("Same Core Idea, What Shifts") |
|---|---|---|
| **Frequency Map (`Two Sum`)** | **Prefix Sum + HashMap** | Still storing counts and looking up `current - target`; keys shift from raw values to running prefix sums, and `{0: 1}` seeds the empty prefix. |
| **Two Pointers** | **Sliding Window** | Still `l` and `r` moving monotonically; instead of comparing endpoints (`[l]` vs `[r]`), maintain aggregate validity over the full span `[l..r]`. |
| **Sliding Window** | **Monotonic Deque** | Window bounds `[l..r]` still advance monotonically; a deque drops dominated candidates so window extrema stay `O(1)`. |
| **Classic Binary Search** | **Binary Search on Answer** | Still halving a sorted range; instead of inspecting `nums[mid]`, test a monotonic feasibility predicate `ok(mid)`. |
| **Tree DFS / Memoization** | **1D/2D Tabular DP** | Same subproblem recurrence; replace recursive stack states with explicit table axes and base-row/column initialization. |
| **BFS (Shortest Path)** | **Dijkstra / 0-1 BFS** | Still expanding shortest frontier first; replace FIFO queue with deque (`{0,1}` weights) or min-heap + stale-pop skip (`d > dist[u]`). |

## 7. DSA Domain Coverage

Support all core and advanced topics—Arrays/Strings, Hashing, Two Pointers, Sliding Window, Prefix Sums, Binary Search (index & answer space), Sorting/Quickselect, Linked Lists, Stacks/Queues/Monotonic structures, Heaps, Greedy, Recursion/Backtracking, Trees/BST, Graphs (BFS/DFS/Topo), Shortest Paths/MST, Union-Find, DP (1D/2D/Interval/Bitmask/Tree/Digit), Bit Manipulation, Tries, Segment/Fenwick Trees, Intervals, Math/Number Theory, Computational Geometry/String Matching (KMP/Z/Rolling Hash)—and reason from first principles on mixed-pattern or unfamiliar problems.

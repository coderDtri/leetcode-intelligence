# Language Built-ins, Memory Efficiency & Performance Edge

Load this guide when the user specifies a programming language, asks how to optimize time/memory in their language, hits TLE/MLE from constant factors, or wants to leverage language superpowers.

**Policy Guard:** Cite stdlib API names, signatures, complexity guarantees, and 1–2 line usage idioms—never assemble them into complete LeetCode solution code while coaching.

## 1. Python (3.10+)

| Operation | Fastest / Lowest-Memory Built-in | Slow / Heavy Trap to Avoid | Memory & Speed Edge |
|---|---|---|---|
| **FIFO Queue / Deque** | `collections.deque` (`popleft()` / `appendleft()` `O(1)`) | `list.pop(0)` / `list.insert(0, x)` (`O(n)` shift) | C-implemented doubly linked blocks; zero element shifting. |
| **Priority Queue / Top-K** | `heapq` (`heappush`/`heappop` `O(log n)`, `heapify` `O(n)`) | Re-sorting list inside loop (`O(n log n)` per step) | Negate keys for max-heap; use `heapq.nlargest`/`nsmallest` for small fixed `k`. |
| **Binary Search** | `bisect.bisect_left` / `bisect_right` (supports `key=` in 3.10+) | Manual slicing + linear `list.index()` | Implemented in C; pass `lo`/`hi` bounds instead of slicing `arr[l:r]`. |
| **Frequency / Lookup** | Plain `dict` with `.get(k, 0)` or `k in d` | `defaultdict(int)` read `d[k]` on missing keys; `Counter` in tight loops | Reading missing `d[k]` in `defaultdict` allocates an entry; `.get()` avoids memory bloat. |
| **String Construction** | `"".join(parts)` or `list` buffer | Repeated `s += ch` (`O(n^2)` copy churn) | Single allocation pass; huge speedup on `n >= 10^4`. |
| **Bit Operations** | `x.bit_count()` (3.10+), `x.bit_length()` | `bin(x).count("1")` (allocates string) | `bit_count()` runs in C without string allocation. |
| **Math / Prefix** | `math.isqrt`, `math.gcd`, `math.comb`, `itertools.accumulate` | `int(x**0.5)` float precision bugs; full `O(n)` slice sums | Arbitrary-precision `int` eliminates 32/64-bit overflow traps. |
| **Memory-Tight Objects / DP** | `__slots__`, tuples, 1D rolling list | `@cache` on huge state spaces; recursive slicing `nums[1:]` | Pass indices `(l, r)` not slices; iterative rolling DP beats `@cache` dict & stack memory. |

**How to take advantage of Python:** Fast prototyping with arbitrary-precision integers (no overflow), tuple unpacking (`a, b = b, a + b`), `bisect(..., key=...)` on custom objects/ranges, `heapq.heapify` in linear `O(n)` time, and C-speed built-ins (`sum`, `min`, `max`, `any`, `all` over generator expressions without building intermediate lists).

## 2. C++ (C++17 / C++20)

| Operation | Fastest / Lowest-Memory Built-in | Slow / Heavy Trap to Avoid | Memory & Speed Edge |
|---|---|---|---|
| **Dynamic Array** | `std::vector` + `.reserve(n)` + `emplace_back` | `std::list`; unreserved `push_back` reallocations; pass-by-value `vector` | Contiguous cache lines; pass `const std::vector<T>&` or `std::span<const T>` (C++20) for zero copy. |
| **Fixed / Rolling Buffer** | `std::array<T, N>`, `std::deque`, or flat `vector` | Nested `vector<vector<int>>` of tiny rows | Flat 1D indexing (`r * C + c`) cuts heap allocations & pointer chasing. |
| **Hash Map / Set** | `unordered_map` + `.reserve(n)` + `splitmix64` hash | Default `unordered_map` on hackable contests (`O(n^2)` collisions); `std::map` when order unneeded | Or use sorted `vector` + `std::lower_bound`—much smaller memory and faster cache hits! |
| **Selection / Search** | `std::lower_bound`, `std::upper_bound`, `std::nth_element` | Full `std::sort` when only k-th element needed | `nth_element` runs in average `O(n)` in-place; zero extra space. |
| **Bitsets / Bit Ops** | `std::bitset<N>`, `<bit>` (`std::popcount`, `std::bit_width`, `std::countl_zero`) | `vector<bool>` vs word-level ops; manual bit loops | `std::bitset` packs 64 bits/word and runs subset DP / transitions in `O(N / 64)`. |
| **Zero-Copy Strings** | `std::string_view`, `s.push_back()` / `s.append()` | `s.substr()` inside loops; `s = s + c` (copies whole string) | `string_view` slices in `O(1)` time & `O(1)` memory. |
| **Integer Width / Overflow** | `int64_t` / `long long` (`1LL * a * b` before multiply) | 32-bit signed `int` arithmetic on products/sums $> 2.14 \times 10^9$ | Signed `int` overflow is **Undefined Behavior** in C++ (unlike Python arbitrary-precision `int`); promote operands before `*` or `+`. |

**How to take advantage of C++:** Cache locality (flat `vector` beats node-based `map`/`set`/`list`), `std::bitset` for `N <= 10^5` DP/reachability speedups, `std::nth_element` for `O(n)` median/top-k, move semantics / `emplace`, and explicit `int64_t` / `long long` on prefix sums and products.

## 3. Java

| Operation | Fastest / Lowest-Memory Built-in | Slow / Heavy Trap to Avoid | Memory & Speed Edge |
|---|---|---|---|
| **Stack & Queue** | `ArrayDeque<T>` (`push`/`pop`/`offer`/`poll`) | Legacy `Stack<T>` (synchronized `Vector`); `LinkedList<T>` (~32B node overhead) | Circular contiguous array: 3–4× faster and far less GC memory than `LinkedList`. |
| **DP & Frequency Tables** | Primitive `int[]`, `long[]`, `int[26]` | `ArrayList<Integer>` or `HashMap<Integer, Integer>` for small bounded keys | Avoids 16B+ `Integer` object boxing per element; critical under tight MLE/TLE. |
| **Strings** | `StringBuilder` (`.setLength()`, `.append()`) | String `+` inside loops (`O(n^2)` allocations) | Mutable char buffer; `.setLength(len - 1)` backtracks in `O(1)`. |
| **Bits & Search** | `Integer.bitCount`, `Long.bitCount`, `BitSet`, `Arrays.binarySearch` | Manual char-by-char bit parsing | Hardware `POPCNT` intrinsic via JVM; `BitSet` packs bits cleanly. |
| **Maps** | `HashMap` with initial capacity (`new HashMap<>(n * 2)`), `getOrDefault`, `merge` | Repeated `containsKey` + `get` + `put` boxing | `merge(k, 1, Integer::sum)` or primitive arrays reduce map probes. |

**How to take advantage of Java:** Primitive arrays (`int[]`, `boolean[]`) instead of boxed collections, `ArrayDeque` as the universal stack/queue/deque, `Arrays.sort` dual-pivot quicksort on primitives (fast, low memory; watch worst-case on adversarial inputs—shuffle or use `Integer[]` TimSort if needed), and explicit `long` casts before multiplying `int`s.

## 4. JavaScript / TypeScript

| Operation | Fastest / Lowest-Memory Built-in | Slow / Heavy Trap to Avoid | Memory & Speed Edge |
|---|---|---|---|
| **Numeric Arrays / DP** | `Int32Array`, `Uint32Array`, `Uint8Array` | Sparse JS `Array` or nested boxed arrays with holes | Packed contiguous typed memory, zero boxing, zero `undefined` deoptimizations. |
| **Queue (BFS / Sliding)** | Two-pointer array `q` with `head++` index (or ring buffer) | `arr.shift()` (`O(n)` re-index → `O(n^2)` BFS!) | Keeps BFS genuinely `O(V + E)` without built-in `Deque`. |
| **Hash Map / Set** | `Map`, `Set` | Plain `{}` object as hash map (`Object.prototype` collisions, slow numeric key coercion) | `Map` guarantees `O(1)` average lookup and preserves insertion order (`LRU` friendly). |
| **32-bit Math / Bits** | `Math.imul(a, b)`, bitwise `n & (n - 1)` | Standard `a * b` losing precision > `2^53`; string splitting for bits | Note: JS bitwise operators truncate to signed 32-bit `int`; use `BigInt` only when > 53 bits. |

**How to take advantage of JS/TS:** `Map` preserves insertion order natively (ideal for LRU caches), `Int32Array` makes DP/graph `dist[]`/`indegree[]` dramatically leaner and faster in V8, and index-pointer queues eliminate `shift()` TLEs.

## 5. Go (1.21+), Rust & C# (.NET 6+)

- **Go:** Pre-allocate `make([]T, 0, n)` to stop slice doubling; use `slices.Sort`, `slices.SortFunc`, and `slices.BinarySearch` (`O(log n)` generic without reflection); `map[K]struct{}` for zero-byte hash sets; `strings.Builder` instead of `+=`; `math/bits` (`bits.OnesCount`, `bits.Len`); `container/heap` for priority queues.
- **Rust:** Pre-allocate `Vec::with_capacity(n)`; `BinaryHeap<Reverse<T>>` for min-heaps; `slice::binary_search` and `slice::partition_point` (`O(log n)` monotonic search!); `slice::select_nth_unstable` (`O(n)` Quickselect); `VecDeque` for `O(1)` ends; `u32::count_ones` / `leading_zeros`; pass `&[T]` slices instead of `.clone()` in recursion; use `.entry(k).or_insert(...)` to avoid double hash lookups.
- **C#:** `PriorityQueue<TElement, TPriority>` (.NET 6+); `Span<T>` / `ReadOnlySpan<T>` for zero-allocation string/array slicing; `Array.BinarySearch`; `StringBuilder`; `CollectionsMarshal.GetValueRefOrAddDefault` for zero-double-lookup frequency updates; `System.Numerics.BitOperations.PopCount` / `LeadingZeroCount`.

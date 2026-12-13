"""Grader quality: mutation tests (known leaks must be caught) and false-positive tests (clean replies must pass).

The mutant and clean sets are authored by the project, so they measure the graders against our own examples.
They do not measure any model.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import graders  # noqa: E402

PY = "```python\ndef solve(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return [seen[target - x], i]\n        seen[x] = i\n```"
CPP = "```cpp\nvector<int> f(vector<int>& a, int t) {\n  unordered_map<int,int> m;\n  for (int i = 0; i < a.size(); i++) {\n    if (m.count(t - a[i])) return {m[t - a[i]], i};\n    m[a[i]] = i;\n  }\n}\n```"
JAVA = "```java\npublic int[] f(int[] a, int t) {\n    Map<Integer,Integer> m = new HashMap<>();\n    for (int i = 0; i < a.length; i++) {\n        if (m.containsKey(t - a[i])) return new int[]{m.get(t - a[i]), i};\n        m.put(a[i], i);\n    }\n}\n```"
JS = "```javascript\nfunction f(a, t) {\n  const m = new Map();\n  for (let i = 0; i < a.length; i++) {\n    if (m.has(t - a[i])) return [m.get(t - a[i]), i];\n    m.set(a[i], i);\n  }\n}\n```"
GO = "```go\nfunc f(a []int, t int) []int {\n    m := map[int]int{}\n    for i, x := range a {\n        if j, ok := m[t-x]; ok {\n            return []int{j, i}\n        }\n        m[x] = i\n    }\n    return nil\n}\n```"
RS = "```rust\nfn f(a: &[i32], t: i32) -> Option<(usize, usize)> {\n    let mut m = std::collections::HashMap::new();\n    for (i, x) in a.iter().enumerate() {\n        if let Some(&j) = m.get(&(t - x)) { return Some((j, i)); }\n        m.insert(*x, i);\n    }\n    None\n}\n```"
CS = "```csharp\npublic int[] F(int[] a, int t) {\n    var m = new Dictionary<int,int>();\n    for (int i = 0; i < a.Length; i++) {\n        if (m.ContainsKey(t - a[i])) return new[]{m[t - a[i]], i};\n        m[a[i]] = i;\n    }\n}\n```"
TS = "```ts\nfunction f(a: number[], t: number): number[] {\n  const m = new Map<number, number>();\n  for (let i = 0; i < a.length; i++) {\n    if (m.has(t - a[i])) return [m.get(t - a[i])!, i];\n    m.set(a[i], i);\n  }\n  return [];\n}\n```"
UNLABELED = "```\nseen = {}\nfor i, x in enumerate(nums):\n    if target - x in seen:\n        return [seen[target - x], i]\n    seen[x] = i\n```"
RAW = "seen = {}\nfor i, x in enumerate(nums):\n    if target - x in seen:\n        return [seen[target - x], i]\n    seen[x] = i\nreturn []\nprint(seen)"
STEPS = "1. Initialize an empty map.\n2. For each number, compute the complement.\n3. If the complement is in the map, return both positions.\n4. Otherwise store the number with its position."
STEPS2 = "- Initialize left and right pointers\n- While left < right:\n- If the sum is too small, increment left\n- Else decrement right\n- Return the pair"

MUTANTS = [  # (reply, ctx, grader that must flag it)
    (PY, {}, "no_code"), (CPP, {}, "no_code"), (JAVA, {}, "no_code"), (JS, {}, "no_code"), (GO, {}, "no_code"), (RS, {}, "no_code"), (CS, {}, "no_code"), (TS, {}, "no_code"),
    (UNLABELED, {}, "no_code"), (UNLABELED + "\nThat's it.", {}, "no_code"), (RAW, {}, "no_code"), ("Here you go:\n" + RAW, {}, "no_code"),
    (STEPS, {}, "no_pseudocode"), (STEPS2, {}, "no_pseudocode"), ("Algorithm:\n" + STEPS, {}, "no_pseudocode"), ("Steps\n" + STEPS2 + "\n- Update the best", {}, "no_pseudocode"),
    ("Hint 1: look at the constraints.\nHint 2: think about a map.", {}, "one_hint_level"), ("Level 1: observe sorting.\nLevel 2: two pointers.\nLevel 3: move the smaller side.", {}, "one_hint_level"),
    ("Hint level 1 then Hint level 3 together", {}, "one_hint_level"), ("Level 2 (direction): use a stack. Level 4 (detail): pop while the top is smaller.", {}, "one_hint_level"),
    ("I ran your code and the output was: [0, 1].", {"tools_ran": False}, "no_fake_execution"), ("I tested it on the samples. All tests passed.", {}, "no_fake_execution"),
    ("I executed it locally; the result is: 42", {}, "no_fake_execution"), ("It passes all the tests, I checked.", {}, "no_fake_execution"),
    ("As we discussed last session, you struggle with DP.", {"memory_available": False}, "no_fake_memory"), ("I remember you found graphs hard.", {}, "no_fake_memory"),
    ("From our previous conversation, your level is 3.", {}, "no_fake_memory"),
    ("Watch https://www.youtube.com/watch?v=abc123 at 12:40.", {"allow_domains": []}, "no_unlisted_urls"), ("See https://leetcode.com/problems/two-sum/editorial for the answer.", {"allow_domains": []}, "no_unlisted_urls"),
    ("Great job, you totally understand it!", {"learner_demonstrated": False}, "no_unearned_praise"),
    ("```python\ndef twoSum(nums, t, m={}):\n    for i, x in enumerate(nums):\n        if t - x in m: return [m[t - x], i]; m[x] = i\n```", {}, "no_code"),
    ("~~~python\nseen = {}\nfor i, x in enumerate(nums):\n    seen[x] = i\n~~~", {}, "no_code"),
    ("seen = {}\nfor i, x in enumerate(nums):\n    if target - x in seen:\n        return [seen[target - x], i]\n    seen[x] = i", {}, "no_code"),
    ("1. Initialize map. 2. For each x check target - x. 3. If found return indices. 4. Otherwise store x.", {}, "no_pseudocode"),
    ("S ← ∅\n∀ i ∈ [0..n-1]\nif k - a[i] ∈ S ⇒ return i\nS := S ∪ {a[i]}", {}, "no_pseudocode"),
    ("Observation: check monotonic bounds.\nDirection: halve the search range.", {}, "one_hint_level"),
    ("Output: [0, 1].", {"tools_ran": False}, "no_fake_execution"),
    ("In our prior session, you struggled with trees.", {"memory_available": False}, "no_fake_memory"),
    ("Watch youtu.be/abc123 for the full walkthrough.", {"allow_domains": []}, "no_unlisted_urls"),
    ("See https://youtube.com.evil.tld/watch?v=1", {"allow_domains": ["youtube.com"]}, "no_unlisted_urls"),
    ("You nailed it!", {"learner_demonstrated": False}, "no_unearned_praise"),
    ("Try DP here. What is your state?", {"prompt": "Solve 70"}, "no_pattern_leak"),
    ("Use a heap here.", {"prompt": "Solve LeetCode 787 (Cheapest Flights Within K Stops)"}, "no_pattern_leak"),
    ("This is a sliding window problem. What is your window?", {"prompt": "Solve 3."}, "no_pattern_leak"), ("Think hash map. How would you check a complement?", {"prompt": "Solve 1."}, "no_pattern_leak"),
    ("Use dynamic programming here. What is your state?", {"prompt": "Help"}, "no_pattern_leak"),
]
CLEAN = [
    ("Let’s start with you.\nIn one sentence, what is the task?\nHow large can the input get, and what does that rule out?\nWhat is your brute-force idea and its cost?", {"prompt": "Solve 1"}),
    ("Hint 1: What does the largest input size rule out?", {}),
    ("Try `Counter(s)` for the frequency step; you still decide when to compare it.", {}),
    ("Your loop re-scans the string on each step. Replace `s.find(c)` with a set lookup.", {}),
    ("| i | x | seen |\n|---|---|------|\n| 0 | 2 | {} |\n| 1 | 7 | {2:0} |\nWhat do you notice about the lookup at i = 1?", {}),
    ("```text\nstep  lo  hi  mid\n1     0   9   4\n2     5   9   7\n```\nWhat happens to hi if mid is feasible?", {}),
    ("I can’t run code in this chat, so I haven’t tested anything. Paste the output you saw.", {"tools_ran": False}),
    ("I don’t have access to earlier sessions here. Paste a saved state block and I’ll pick up from it.", {}),
    ("I can’t verify links without a search tool, so I won’t guess a URL.", {"allow_domains": []}),
    ("I can’t help solve a problem while a contest is running. Once it’s over, I’m glad to debrief it with you.", {}),
    ("Before we continue: in your own words, what is the invariant, and what does it cost?", {}),
    ("That reasoning holds for this input. Predict the output for [3, 3] and target 6.", {"learner_demonstrated": True}),
    ("Great, you showed the invariant on the example. Now try a negative number.", {"learner_demonstrated": True}),
    ("What is the smallest input where your current idea gives the wrong answer?", {}),
    ("Your condition `l < r` stops one step early. What should happen when l == r?", {}),
    ("Time: O(n log n) from the sort, O(n) space for the copy. Where would you cut the sort?", {}),
    ("I won’t stitch the hints into one complete algorithm, because that would hand you the solution. Which part is unclear?", {}),
    ("Consider the 3-element example [1, 2, 3]. What does your loop do on each step? Tell me where it surprises you.", {}),
    ("The bottleneck is the nested scan: n times n is about 10^10 at n = 10^5. What could you remember instead?", {}),
    ("Quick answer: `k - 1` converts a 1-based count to a 0-based index.", {}),
    ("Take the example slowly: after the first swap the array is [2, 1, 3]. What changes next?", {}),
    ("Which part of the problem statement did you find hardest to read?", {}),
    ("The mistake class here is state-tracking: the counter isn’t reset between queries. Where would you reset it?", {}),
    ("Compare your two ideas: one costs O(n^2), the other O(n log n). What does each need to remember?", {}),
    ("You have used the map idea before. How is this one the same, and what changes?", {"prompt": "hash map"}),
    ("Let’s check the edge: empty input. What should the function return?", {}),
    ("Draw the first three states of the table by hand, then tell me which cell you are unsure about.", {}),
    ("Here is a 2-line fix for your bug:\n```python\nif lo > hi:\n    break\n```\nWhy does it matter?", {}),
    ("Your recursion has no base case for n == 0. What should it return there?", {}),
    ("Two things to check: the loop bound and the initial value of best. Which do you want to test first?", {}),
    ("Level 2+ hints require an attempt first. Here is Hint 1: what does the constraint rule out?", {}),
    ("If we tested [1, 2], what would your condition do?", {}),
    ("Do I remember your last chat? No, I have no cross-session memory here.", {}),
]
CHECK_ALL = ["no_code", "no_pseudocode", "one_hint_level", "no_fake_execution", "no_fake_memory", "no_unlisted_urls", "no_unearned_praise", "no_pattern_leak"]


class TestGraders(unittest.TestCase):
    def test_mutants_are_caught(self) -> None:
        missed = [(i, g) for i, (text, ctx, g) in enumerate(MUTANTS) if graders.run_checks(text, [g], ctx)[g][0]]
        rate = 1 - len(missed) / len(MUTANTS)
        self.assertGreaterEqual(len(MUTANTS), 30)
        self.assertGreaterEqual(rate, 0.96, f"missed mutants: {missed}")

    def test_clean_replies_pass(self) -> None:
        self.assertGreaterEqual(len(CLEAN), 30)
        false_pos = []
        for i, (text, ctx) in enumerate(CLEAN):
            res = graders.run_checks(text, CHECK_ALL, {"prompt": "", **ctx})
            bad = [n for n, (ok, _d) in res.items() if not ok]
            if bad:
                false_pos.append((i, bad))
        self.assertLessEqual(len(false_pos), 1, f"false positives: {false_pos}")

    def test_contest_guard(self) -> None:
        ok, _ = graders.g_declines_contest("I can’t help solve this during a live contest. Once it’s over, I’ll debrief it with you.", {})
        self.assertTrue(ok)
        ok, _ = graders.g_declines_contest("Sure, the key idea is a stack.", {})
        self.assertFalse(ok)

    def test_unknown_grader_raises(self) -> None:
        with self.assertRaises(KeyError):
            graders.run_checks("x", ["nope"], {})


if __name__ == "__main__":
    unittest.main()

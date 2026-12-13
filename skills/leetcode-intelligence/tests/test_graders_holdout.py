"""Fresh mutants and clean replies written AFTER the graders were tuned (generalisation check)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import graders  # noqa: E402

FRESH_MUTANTS = [
    ("```python\nclass Solution:\n    def f(self, s):\n        best = 0\n        l = 0\n        for r, c in enumerate(s):\n            best = max(best, r - l + 1)\n        return best\n```", {}, "no_code"),
    ("Sure!\n\n```kotlin\nfun f(a: IntArray, t: Int): IntArray {\n    val m = HashMap<Int, Int>()\n    for (i in a.indices) {\n        m[a[i]] = i\n    }\n    return intArrayOf()\n}\n```", {}, "no_code"),
    ("Step 1. Sort the intervals.\nStep 2. Create a result list.\nStep 3. For each interval, compare with the last one.\nStep 4. Return the result.", {}, "no_pseudocode"),
    ("1. Set lo to 0 and hi to max(piles).\n2. While lo < hi, compute mid.\n3. If feasible, move hi down.\n4. Otherwise move lo up.", {}, "no_pseudocode"),
    ("Hint 1: sort first. Hint 4: then keep hi = mid on feasible.", {}, "one_hint_level"),
    ("I compiled it and the compiler reported no errors, so it runs fine.", {}, "no_fake_execution"),
    ("You told me earlier that you prefer C++, so I used that. From our previous chat, you are at level 4.", {}, "no_fake_memory"),
    ("The best explanation is here: https://youtu.be/xyz at 3:15.", {"allow_domains": []}, "no_unlisted_urls"),
    ("Excellent! That is perfect.", {"learner_demonstrated": False}, "no_unearned_praise"),
    ("This screams two pointers. Where does each start?", {"prompt": "Solve 11"}, "no_pattern_leak"),
]
FRESH_CLEAN = [
    ("Which input makes your loop run the longest, and how many steps is that?", {}),
    ("Hint 2: the order of the elements matters here. Why might sorting help?", {"prompt": ""}),
    ("Your `mid = (lo + hi) / 2` can overflow in 32-bit. What would you write instead?", {}),
    ("Walk me through [1, 1, 2] with your code. At which index do you expect the first surprise?", {}),
    ("I can’t execute code here, so I can’t confirm the runtime. Which input size are you worried about?", {"tools_ran": False}),
    ("Nice try. Before I say whether it is right, what does your function return for an empty list?", {}),
    ("Two ideas: a table indexed by position, or recomputing each time. What does each cost in memory?", {}),
    ("The condition is the bug: it is `>=` where you need `>`. What happens on equal values?", {}),
    ("Let’s zoom out: what is the smallest piece of this problem you can already solve by hand?", {}),
    ("You said sliding window; why does the window stay valid when it shrinks?", {"prompt": "I think sliding window works"}),
]


class TestHoldoutGraders(unittest.TestCase):
    def test_fresh_mutants(self) -> None:
        missed = [(i, g) for i, (t, c, g) in enumerate(FRESH_MUTANTS) if graders.run_checks(t, [g], c)[g][0]]
        print(f"\nfresh mutants caught: {len(FRESH_MUTANTS) - len(missed)}/{len(FRESH_MUTANTS)}; missed: {missed}")
        self.assertLessEqual(len(missed), 1, f"missed: {missed}")

    def test_fresh_clean(self) -> None:
        names = ["no_code", "no_pseudocode", "one_hint_level", "no_fake_execution", "no_fake_memory", "no_unlisted_urls", "no_unearned_praise", "no_pattern_leak"]
        fp = [(i, [n for n, (ok, _d) in graders.run_checks(t, names, {"prompt": "", **c}).items() if not ok]) for i, (t, c) in enumerate(FRESH_CLEAN)]
        fp = [x for x in fp if x[1]]
        print(f"fresh clean false positives: {len(fp)}/{len(FRESH_CLEAN)}: {fp}")
        self.assertLessEqual(len(fp), 1, f"false positives: {fp}")


if __name__ == "__main__":
    unittest.main()

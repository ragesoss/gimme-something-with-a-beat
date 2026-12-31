# SPDX-License-Identifier: GPL-3.0-only
"""Study 0d. Check folding directly on strings, including a pair that fails it."""
from itertools import combinations
import unittest

from research import rhythm_widths as widths
import rhythm


def mask(s):
    return sum((c == "x") << i for i, c in enumerate(s))


def difference(loops, offsets):
    n = len(loops[0])

    def hits(s):
        return sum(all(s[(i + j) % n] == "x" for j in offsets) for i in range(n))

    x, y = loops
    return hits(x) - hits(y)


class FoldedTests(unittest.TestCase):
    def test_insert_rests(self):
        for step in range(1, 7):
            n = 12 * step
            loops = ["".join(c + "." * (step - 1) for c in s) for s in rhythm.REVERSALS]
            x, y = map(mask, loops)
            shape = (0, step, 2*step, 4*step)
            self.assertEqual(rhythm.separating_shape(n, x, y), shape)
            self.assertEqual(difference(loops, shape), -1)
            self.assertTrue(widths.foldable(n, x, y))
            self.assertEqual(widths.family(n, x, y), "opposite" if step == 1 else "fold")
        repeated = [mask(s * 2) for s in rhythm.REVERSALS]
        self.assertEqual(widths.family(24, *repeated), "repeat")

    def test_a_tie_that_does_not_fold(self):
        loops = ".....x.xx.x..x.x....xxxx", ".....xxxx....x.x..x.xx.x"
        x, y = map(mask, loops)
        for order in (1, 2, 3):
            for shape in combinations(range(24), order):
                self.assertEqual(difference(loops, shape), 0)
        self.assertEqual(difference(loops, (0, 1, 2, 3)), 0)
        self.assertEqual(difference(loops, (12, 1, 2, 3)), 2)
        self.assertEqual(widths.family(24, x, y), "other")
        self.assertEqual(rhythm.separating_shape(24, x, y), (0, 1, 3, 6))
        self.assertEqual(difference(loops, (0, 1, 3, 6)), 1)
        for loop, half in zip(loops, ("010111111111", "011111111101")):
            delayed = "".join(str((a == "x") + (b == "x"))
                              for a, b in zip(loop, loop[4:] + loop[:4]))
            self.assertEqual(delayed, half * 2)

    def test_room_for_two_pairs(self):
        # Generate every choice of starts including crossings and wraparound.
        for m in range(6, 49):
            limit = m - (2*m//3 + 1)
            for p in range(1, limit + 1):
                for q in range(p, limit + 1):
                    hidden = []
                    for r in range(m):
                        corners = sorted({0, p, r, (r + q) % m})
                        if len(corners) < 4:
                            continue
                        gaps = [b - a for a, b in zip(corners, corners[1:] + [m])]
                        if max(gaps) <= limit:
                            hidden.append(r)
                    self.assertEqual(hidden, list(range(m - q - limit, p + limit + 1)))
                    self.assertLessEqual(len(hidden), p)

    def test_pure_python_census(self):
        for n, pairs, width in [(12, 1, 5), (16, 4, 6), (18, 7, 7)]:
            counts = widths.census(n)
            self.assertEqual(sum(counts.values()), pairs)
            self.assertEqual({category for category, _ in counts}, {"opposite"})
            self.assertEqual(max(w for _, w in counts), width)


if __name__ == "__main__":
    unittest.main()

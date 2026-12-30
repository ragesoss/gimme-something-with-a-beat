# SPDX-License-Identifier: GPL-3.0-only
"""Direct string checks, independent of the study's bit masks and recursion."""

from collections import Counter, defaultdict
from itertools import combinations, product
import unittest

import rhythm as r


def rotations(s):
    return [s[i:] + s[:i] for i in range(len(s))]


def pattern(word, n):
    return "".join("x" if word & (1 << i) else "." for i in range(n))


def windows(s, width):
    return Counter(t[:width] for t in rotations(s))


def hits(s, shape):
    return sum(all(t[j] == "x" for j in shape) for t in rotations(s))


class CircleTests(unittest.TestCase):
    def test_necklaces(self):
        for n in range(1, 12):
            expected = {min(rotations("".join(s))) for s in product(".x", repeat=n)}
            actual = [pattern(w, n) for w in r.necklaces(n)]
            self.assertCountEqual(actual, expected)

    def test_all_reports_by_direct_count(self):
        for n in range(6, 10):
            loops = {min(rotations("".join(s))) for s in product(".x", repeat=n)}
            for width, reports, groups in r.partitions(n):
                shapes = [c for k in range(1, 5) for c in combinations(range(width), k)]
                direct = defaultdict(list)
                for s in loops:
                    direct[tuple(hits(s, c) for c in shapes)].append(s)
                self.assertEqual(reports, len(direct))
                self.assertEqual({frozenset(v) for v in direct.values() if len(v) > 1},
                                 {frozenset(pattern(w, n) for w in g) for g in groups})

    def test_reversal_and_one_more_shape(self):
        a, b = r.REVERSALS
        self.assertIn(b, rotations(a[::-1]))
        self.assertNotIn(b, rotations(a))
        for k in (1, 2, 3):
            for shape in combinations(range(12), k):
                self.assertEqual(hits(a, shape), hits(b, shape))
        self.assertEqual([hits(s, (0, 1, 2, 4)) for s in (a, b)], [0, 1])
        self.assertEqual(list(r.partitions(12, 2))[-1][1], 201)
        _, reports, unresolved = list(r.partitions(12, 3))[-1]
        self.assertEqual(reports, 351)
        self.assertEqual(len(unresolved), 1)
        self.assertCountEqual([pattern(w, 12) for w in unresolved[0]],
                              [min(rotations(s)) for s in (a, b)])

    def test_lower_bound_even_with_all_the_rests(self):
        for n in range(6, 101):
            a, b = r.sparse_pair(n)
            length = 2*n//3
            self.assertEqual(len(a), n)
            self.assertIn(b, rotations(a[::-1]))
            self.assertNotIn(b, rotations(a))
            self.assertEqual(windows(a, length - 1), windows(b, length - 1))
            self.assertNotEqual(windows(a, length), windows(b, length))

    def test_threshold(self):
        for n in range(6, 19):
            width, reports, groups = list(r.partitions(n))[-1]
            self.assertEqual((width, groups), (2*n//3, []))
            self.assertEqual(reports, sum(1 for _ in r.necklaces(n)))

    def test_three_switches(self):
        for m in range(6, 61):
            x, y = r.switch_pair(2*m)
            self.assertIn(y, rotations(x[::-1]))
            self.assertNotIn(y, rotations(x))
            self.assertTrue(all(x[i] != x[i+m] for i in range(m)))
            width = 2*m//3
            self.assertEqual(windows(x, width), windows(y, width))
            shape = (0, 1, m//3, width)
            self.assertEqual(hits(x, shape) - hits(y, shape), 1)
        self.assertEqual({min(rotations(s)) for s in r.switch_pair(12)},
                         {min(rotations(s)) for s in r.REVERSALS})

    def test_fourth_width_after_triples(self):
        self.assertEqual(r.fourth_width(11), (0, 0))
        for n, pairs in [(12, 1), (14, 1), (16, 4), (18, 7)]:
            self.assertEqual(r.fourth_width(n), (pairs, n//3 + 1))

    def test_folded_square_and_other_gaps(self):
        for m in range(6, 25):
            for other in combinations(range(1, m), 3):
                corners = (0, *other, m)
                gap = max(b - a for a, b in zip(corners, corners[1:]))
                if 4 * gap == m:
                    self.assertEqual(other, (m//4, m//2, 3*m//4))
                else:
                    self.assertLessEqual(m - gap + 1, (3*m + 3)//4)
        for d in (1, 2):
            for half in product((-1, 1), repeat=4*d):
                signs = half + tuple(-v for v in half)
                self.assertEqual(sum(row[0]*row[d]*row[2*d]*row[3*d]
                                     for row in rotations(signs)), 0)

    def test_continuation(self):
        a, b = r.REVERSALS
        self.assertEqual([r.memory(s) for s in (a, b, "....", "x.x.", "x" + "."*11)],
                         [4, 4, 0, 1, 11])
        self.assertEqual(windows(a, 4), windows(b, 4))
        self.assertEqual([r.continuations(s, 5)["x...x"] for s in (a, b)],
                         [{"x"}, {"."}])
        self.assertEqual(len(windows(a, 5) & windows(b, 5)), 4)
        self.assertFalse(windows(a, 6) & windows(b, 6))
        for n in range(2, 25):
            self.assertEqual(r.memory("x" + "." * (n - 1)), n - 1)

    def test_missing_hit(self):
        a, b = r.REVERSALS
        self.assertEqual(a[:5] + "." + a[6:], b[:11] + ".")
        for loop, expected in [(a, 0), (b, 1)]:
            for first in rotations(loop):
                for second in rotations(loop):
                    for i in range(12):
                        damaged = second[:i] + "." + second[i+1:]
                        best = max((damaged, first), key=lambda s: s.count("x"))
                        self.assertEqual(hits(best, (0, 1, 2, 4)), expected)


if __name__ == "__main__":
    unittest.main()

# SPDX-License-Identifier: GPL-3.0-only
"""Study 0f. Compare direct switches, boundary products and the bit counts."""
from itertools import combinations, combinations_with_replacement, product
from math import prod
import unittest

import rhythm


def word(s):
    return sum(1 << i for i, c in enumerate(s) if c == "x")


def direct(s, offsets):
    return sum(sum(s[(i+j) % len(s)] == "x" for j in offsets) % 2
               for i in range(len(s)))


class SwitchTests(unittest.TestCase):
    def test_exactly_one_or_two_runs(self):
        for width in range(1, 11):
            selections = []
            for bits in product((0, 1), repeat=width):
                if bits[0] and bits[-1] and sum(a < b for a, b in zip(bits, bits[1:])) <= 1:
                    selections.append(tuple(j for j, b in enumerate(bits) if b))
            self.assertCountEqual(selections, rhythm.intervals(width))

    def test_wraparound_and_repeated_endpoints(self):
        for m in range(6, 9):
            k = 2*m//3
            for loop in product(".x", repeat=m):
                signs = [1]
                for hit in loop * 2:
                    signs.append(signs[-1] * (-1 if hit == "x" else 1))
                self.assertEqual(signs[m], (-1)**loop.count("x"))
                self.assertEqual(signs[-1], 1)
                bits = word(loop)
                for a, b, c, d in combinations_with_replacement(range(k + 1), 4):
                    selected = (*range(a, b), *range(c, d))
                    tally = direct(loop, selected)
                    self.assertEqual(rhythm.parity_count(bits, m, selected), tally)
                    total = sum(signs[i+a]*signs[i+b]*signs[i+c]*signs[i+d]
                                for i in range(m))
                    self.assertEqual(total, m - 2*tally)

    def test_direction_and_a_missing_hit(self):
        ab, cd = rhythm.REVERSALS, rhythm.sparse_pair(12)
        for (left, right), offsets, counts in [(ab, (0, 2, 3, 4), [2, 10]),
                                               (cd, (0, 4, 5, 6, 7), [7, 11])]:
            for k in range(1, 13):
                self.assertEqual(direct(left, range(k)), direct(right, range(k)))
            self.assertEqual([direct(s, offsets) for s in (left, right)], counts)
        a, b = ab
        damaged = a[:5] + "." + a[6:]
        self.assertEqual(damaged, b[:11] + ".")
        self.assertEqual(direct(damaged, (0, 2, 3, 4)), 6)

    def test_even_products_on_signs(self):
        # Include zero means, odd periods and both choices of global sign.
        for n in range(1, 11):
            classes = {}
            shapes = [(0, *s) for r in (1, 3) for s in combinations(range(1, n), r)]
            for signs in product((-1, 1), repeat=n):
                canonical = min(tuple(v * signs[i] for v in signs[i:] + signs[:i])
                                for i in range(n))
                if signs != canonical:
                    continue
                report = tuple(sum(prod(signs[(i+j) % n] for j in shape)
                                   for i in range(n)) for shape in shapes)
                self.assertNotIn(report, classes)
                classes[report] = signs

    def test_two_bars_one_error(self):
        offsets = (0, 2, 3, 4)
        for loop, expected in zip(rhythm.REVERSALS, [{6, 8}, {16, 18}]):
            totals = set()
            for i, j in product(range(12), repeat=2):
                bars = (loop[i:] + loop[:i]) + (loop[j:] + loop[:j])
                for k in range(24):
                    flipped = "." if bars[k] == "x" else "x"
                    observed = bars[:k] + flipped + bars[k+1:]
                    totals.add(direct(observed[:12], offsets) + direct(observed[12:], offsets))
            self.assertEqual(totals, expected)

    def test_widths_by_number_of_hits(self):
        for n in range(6, 19):
            k = 2*n//3
            self.assertEqual(rhythm.parity_widths(n), (k - int(n % 2 == 0), k))


if __name__ == "__main__":
    unittest.main()

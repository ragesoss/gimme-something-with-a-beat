# SPDX-License-Identifier: GPL-3.0-only
"""Bounds on recorded strength variation and the cost of a random check."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
import unittest

import calibration as c
from transfer import samples
import variation as v


class Variation(unittest.TestCase):
    def test_continuous_strength_exclusions(self):
        # Study 2g separately verifies PROFILE and the coarse timing cuts.
        regions = {(i, w): (start, stop, grid[0][0], grid[-1][0])
                   for i, w, start, stop, grid in v.checks()}
        self.assertEqual(regions, {
            (1, v.CAP): (900, 1100, 5250, 12000),
            (1, v.LOW): (900, 1100, 4135, 12000),
            (1, v.HIGH): (900, 1100, 4000, 5035),
            (1, v.TOP): (900, 1100, 5290, 12000)})
        for (_, w), minimum in c.verify(v.checks(), v.CUT).items():
            self.assertGreater(minimum, v.CUT[w])

    def test_measured_difference(self):
        y = (c.WEAK, c.STRONG)
        self.assertEqual(v.spread(map(v.enclose, y)), (Q("1.08"), Q("1.25")))
        for pair, difference in ((v.CLOSE, Q("1.089")), (v.FAR, Q("1.247"))):
            self.assertEqual(pair[1][1]-pair[0][1], difference)
            for case, counts in zip(pair, y):
                self.assertLess(c.error(case, counts), 5)
                lo, hi = v.enclose(counts)
                self.assertLessEqual(lo, case[1])
                self.assertLess(case[1], hi)

    def test_distinct_extremes(self):
        self.assertEqual(v.spread([(4, 12)]), (0, 0))
        self.assertEqual(v.spread([(4, 12), (7, 8)]), (0, 5))
        boxes = [(1, 2), (1, 4), (2, 3), (4, 6)]
        for group in product(boxes, repeat=3):
            spans = [max(x)-min(x) for x in product(*(range(a, b+1) for a, b in group))]
            self.assertEqual(v.spread(group), (min(spans), max(spans)))
        for bad in ([], [(2, 1)]):
            with self.assertRaises(ValueError):
                v.spread(bad)

    def test_same_coarse_report_for_forty_performances(self):
        seen = set()
        for firm, band, timing in ((False, v.WEAK, (1000, 1100)), (True, v.FIRM, (900, 1000))):
            for i in range(1, 21):
                case = v.performance(i, firm)
                self.assertLess(c.error(case, c.TARGET), 25)
                clean = v.inspect(case)
                self.assertLess(c.error(case, clean), .36)
                seen.add(clean)
                self.assertEqual(v.enclose(clean), band)
                if i == 11:
                    start = (3 if firm else 1)*64800
                    self.assertEqual(clean, tuple(samples("02-calibration.wav",
                                                         [start+k for k in c.FRAMES])))
            self.assertEqual(c.locate(c.TARGET, band), timing)
            self.assertEqual(v.common_band([band]*12), band)
        self.assertEqual(len(seen), 40)
        self.assertIsNone(v.common_band([v.WEAK, v.FIRM]))
        self.assertIsNone(v.common_band([(4, 12)]))
        self.assertEqual(v.spread((v.WEAK, v.FIRM)), (Q("0.9"), Q("1.29")))


class Sampling(unittest.TestCase):
    def test_two_exception_boundary(self):
        # Count the placements of three exceptions missed by any fixed n checks.
        for n, expected in [(11, Q(7, 95)), (12, Q(14, 285))]:
            missed = sum(all(i >= n for i in places) for places in combinations(range(20), 3))
            self.assertEqual(Q(missed, comb(20, 3)), expected)
            self.assertEqual(v.false_claim(20, n, 2), expected)
        self.assertEqual([v.checks_needed(20, k) for k in range(5)], [19, 16, 12, 10, 9])
        self.assertEqual(v.checks_needed(20, 2, 0), 18)
        self.assertEqual(v.false_claim(20, 19, 0), Q(1, 20))

    def test_all_small_populations(self):
        # Every split into two disjoint bands plus notes in neither.
        for total in range(1, 10):
            for n in range(1, total+1):
                for k in range(total):
                    def false_draws(size):
                        return comb(size, n) if total-size > k else 0
                    count = max(false_draws(a)+false_draws(b)
                                for a in range(total+1) for b in range(total+1-a))
                    self.assertEqual(v.false_claim(total, n, k), Q(count, comb(total, n)))

    def test_no_empty_draw_or_bad_population(self):
        for bad in ((20, 0, 2), (20, 21, 2), (0, 1, 0), (10, 2, -1)):
            with self.assertRaises(ValueError):
                v.false_claim(*bad)
        with self.assertRaises(ValueError):
            v.common_band([])
        with self.assertRaises(ValueError):
            v.performance(21, False)


if __name__ == "__main__":
    unittest.main()

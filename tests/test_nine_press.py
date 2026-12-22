# SPDX-License-Identifier: GPL-3.0-only
"""Study 3m. Nine on demand, and the limits of the seven-pair example."""

from itertools import product
import unittest

import choose_press as ten
import fixed_press as fixed
from joint_press import LENGTH, OLD
from minimum_press import pairs
import nine_press as n
from press_bounds import marked
from press_duration import predict, report


def model(row):
    t, w, c = row
    return float(t), float(w), tuple(map(float, c))


class Nine(unittest.TestCase):
    def test_plans_and_ties(self):
        self.assertEqual(n.PILOT, ten.PILOT)
        table = n.TABLE
        cuts, plans = table["cuts"], table["plans"]
        self.assertEqual(cuts, sorted(set(cuts)))
        self.assertEqual((len(cuts), len(plans)), (22, 23))
        self.assertEqual(cuts[4:6], [-782, -743])
        self.assertEqual(len(n.pool(table)), 49)
        for j, cut in enumerate(cuts):
            self.assertEqual(n.choose(2340, 2574+cut-.001), ten.frames(j, table))
            self.assertEqual(n.choose(2340, 2574+cut), ten.frames(j+1, table))
        for extra, first, second in plans:
            f = n.PILOT+tuple(extra)
            self.assertEqual(len(f), 9)
            self.assertEqual(len(set(f)), 9)
            self.assertFalse(set(f).intersection(OLD))
            self.assertTrue(all(192 <= i < LENGTH-192 for i in f))
            self.assertTrue(first and second)
            for cap, h, w in first+second:
                self.assertEqual(len(w), 9)
                self.assertTrue(any(w))
                self.assertTrue(all(isinstance(v, int) for v in (cap, h, *w)))

    def test_recorded_counts_in_synthetic_clips(self):
        for width, want in zip((0, 10, 20), (8, 9.5, 12)):
            calls = []

            def read(i):
                calls.append(i)
                return report(width, (i,))[0]

            self.assertEqual(n.nine(read), want)
            self.assertEqual(calls, [22631, 23831, 23340, 23395, 23380, 23435, 281, 15035, 23981])
        for i in (0, 1, 8):
            data = iter([0]*i+[float("inf")]+[0]*(8-i))
            with self.assertRaises(ValueError):
                n.nine(lambda _: next(data))

    def test_all_timings(self):
        self.assertEqual(ten.BANDS, ((1.5, 16), (4, 17.5)))
        for test in range(2):
            plans, long = ten.check(test, n.TABLE)
            self.assertEqual(len(plans), 23)
            self.assertTrue(all(n > 0 for n in [*plans, long]))

    def test_all_shared_choices_on_previous_pairs(self):
        split = switch = 0
        for pair in pairs():
            a, b = map(model, pair)
            x, y = predict(n.PILOT, *a), predict(n.PILOT, *b)
            if any(abs(u-v) > 14 for u, v in zip(x, y)):
                split += 1
                continue
            lo = ten.branch(min(x[0], y[0])+7, max(x[1], y[1])-7, n.TABLE)
            hi = ten.branch(max(x[0], y[0])-7, min(x[1], y[1])+7, n.TABLE)
            self.assertIn(hi-lo, (0, 1))
            switch += hi > lo
            for j in range(lo, hi+1):
                extra = n.TABLE["plans"][j][0]
                gaps = [abs(u-v) for u, v in zip(predict(extra, *a), predict(extra, *b))]
                self.assertGreater(max(gaps), 14)
        self.assertEqual((split, switch), (7, 23))

    def test_seven_disjoint_sets(self):
        groups = n.check_pool()
        pool = n.pool(n.TABLE) | n.pool(ten.TABLE)
        self.assertEqual(len(pool), 60)
        self.assertEqual([len(g & pool) for g in groups], [11, 10, 1, 1, 2, 1, 5])
        self.assertFalse(frozenset.intersection(*groups))
        self.assertNotIn(n.OUTSIDE, pool)
        self.assertEqual([j for j, g in enumerate(groups, 1) if n.OUTSIDE not in g], [5])
        self.assertIn(23285, groups[4])
        frames = [(i, fixed.free(i)) for i in range(LENGTH)]
        *seven, eighth = n.rivals()
        for (pilots, step, rise), group in zip(seven, groups, strict=True):
            pair = model(step), model(rise)
            self.assertEqual(frozenset(fixed.distinguishing(frames, pair)), group)
            chosen = n.choose(*pilots)
            self.assertEqual(len(set(chosen) & group), 1)
            # Hold the pilot replies fixed and try every corner of the
            # seven-dimensional error box for both performances.
            for history in pair:
                x = predict(chosen[2:], *history)
                for signs in product((-7, 7), repeat=7):
                    values = pilots+[a+b for a, b in zip(x, signs)]
                    reports = dict(zip(chosen, values, strict=True))
                    self.assertLessEqual(abs(n.nine(reports.__getitem__)-history[1]), 8)
        pilots, step, rise = eighth
        self.assertEqual(pilots, [2339, 1794])
        for history in (step, rise):
            x = predict(n.PILOT+(23285, n.OUTSIDE), *model(history))
            self.assertTrue(all(abs(u-v) <= 7 for u, v in zip(x, [*pilots, 1987, -918])))
        with self.assertRaises(ValueError):
            marked((step, rise), n.readings(2), shared=[(n.PILOT[0], 0)])


if __name__ == "__main__":
    unittest.main()

# SPDX-License-Identifier: GPL-3.0-only
"""Study 3n. Eight requests, both timing bounds and the conditional minimum."""

from itertools import combinations, product
import unittest

import choose_press as ten
import eight_press as e
from joint_press import LENGTH, OLD
from minimum_press import pairs
import nine_press as nine
from press_duration import predict, report


def samples(frames, model):
    t, w, c = model
    return predict(frames, float(t), float(w), tuple(map(float, c)))


class Eight(unittest.TestCase):
    def test_plans_and_ties(self):
        table = e.TABLE
        cuts, plans = table["cuts"], table["plans"]
        self.assertEqual(cuts, sorted(set(cuts)))
        self.assertEqual((len(cuts), len(plans)), (22, 23))
        self.assertEqual(len(nine.pool(table)), 48)
        self.assertEqual(e.POOL-(nine.pool(ten.TABLE) | nine.pool(nine.TABLE)), {23654})
        for j, cut in enumerate(cuts):
            self.assertEqual(e.choose(2340, 2574+cut-.001), ten.frames(j, table))
            self.assertEqual(e.choose(2340, 2574+cut), ten.frames(j+1, table))
        for extra, first, second in plans:
            f = e.PILOT+tuple(extra)
            self.assertEqual(len(f), 8)
            self.assertEqual(len(set(f)), 8)
            self.assertFalse(set(f).intersection(OLD))
            self.assertTrue(all(192 <= i < LENGTH-192 for i in f))
            self.assertTrue(first and second)
            for cap, h, w in first+second:
                self.assertEqual(len(w), 8)
                self.assertTrue(any(w))
                self.assertTrue(all(isinstance(v, int) for v in (cap, h, *w)))

    def test_three_synthetic_clips(self):
        for width, want in zip((0, 10, 20), (8, 8, 12)):
            calls = []

            def read(i):
                calls.append(i)
                return report(width, (i,))[0]

            self.assertEqual(e.eight(read), want)
            self.assertEqual(calls, [22631, 23831, 786, 14122, 23340, 23395, 23449, 23886])
        for i in (0, 1, 7):
            data = iter([0]*i+[float("inf")]+[0]*(7-i))
            with self.assertRaises(ValueError):
                e.eight(lambda _: next(data))

    def test_all_timings(self):
        self.assertEqual(ten.BANDS, ((1.5, 16), (4, 17.5)))
        for j, rows in enumerate((113, 112)):
            self.assertEqual(sum(len(plan[j+1]) for plan in e.TABLE["plans"]), rows)
            counts, long = ten.check(j, e.TABLE)
            self.assertEqual(len(counts), 23)
            self.assertTrue(all(n > 0 for n in [*counts, long]))

    def test_previous_94_pairs(self):
        split = switch = 0
        for a, b in pairs():
            x, y = samples(e.PILOT, a), samples(e.PILOT, b)
            if any(abs(u-v) > 14 for u, v in zip(x, y)):
                split += 1
                continue
            lo = ten.branch(min(x[0], y[0])+7, max(x[1], y[1])-7, e.TABLE)
            hi = ten.branch(max(x[0], y[0])-7, min(x[1], y[1])+7, e.TABLE)
            self.assertIn(hi-lo, (0, 1))
            switch += hi > lo
            for j in range(lo, hi+1):
                extra = e.TABLE["plans"][j][0]
                gaps = [abs(u-v) for u, v in zip(samples(extra, a), samples(extra, b))]
                self.assertGreater(max(gaps), 14)
        self.assertEqual((split, switch), (7, 37))

    def corners(self, replies, pair):
        frames = e.choose(*replies)
        for model in pair:
            x = samples(frames[2:], model)
            for signs in product((-7, 7), repeat=6):
                y = [*replies, *(a+b for a, b in zip(x, signs))]
                reports = dict(zip(frames, y, strict=True))
                self.assertLessEqual(abs(e.eight(reports.__getitem__)-model[1]), 8)

    def test_split_sixth_plan(self):
        self.assertEqual(e.TABLE["cuts"][4:7], [-792, -766, -738])
        old = nine.pool(ten.TABLE) | nine.pool(nine.TABLE)
        for j in (5, 6):
            self.assertTrue(old.issuperset(e.TABLE["plans"][j][0]))
        plans = [7, 7, 6, 6, 7, 7, 6, 6]
        for j, (replies, step, rise) in zip(plans, nine.rivals(), strict=True):
            self.assertEqual(e.choose(*replies), ten.frames(j-1, e.TABLE))
            self.corners(replies, (step, rise))

    def test_every_step_against_every_rise(self):
        self.assertEqual(e.crossed(), (93, 401, 31, 0))

    def test_three_anywhere_cannot_work(self):
        self.assertEqual(e.check_all_frames(), (63, 57))
        self.assertEqual(e.TRIAL, (23050, 23187, 23162, 23310))
        self.assertEqual(e.TRIAL_REPLIES, (-667, 841, -1366, -938))

    def test_same_two_replies_force_six(self):
        replies, models = e.rivals()
        self.assertEqual(replies, [2349, 1785])
        self.assertEqual(e.choose(*replies)[2:], (294, 13249, 23122, 23176, 23231, 23667))
        self.assertEqual(len(e.POOL), 61)
        groups = e.check_pool()
        self.assertEqual(len(groups), 10)
        for pair in models:
            self.corners(replies, pair)
        allowed = [g & e.POOL for g in groups]
        self.assertEqual(allowed[:3], [{23122}, {23176}, {23231}])
        self.assertTrue(set().union(*allowed[:3]).isdisjoint(set().union(*allowed[3:])))
        # Hand proof. A mark for pair 7 must help with pairs 8 to 10,
        # leaving both 5 and 6 for the mark for pair 4.
        four, five, six, seven, a, b, c = allowed[3:]
        self.assertFalse(four & seven)
        self.assertFalse(four & a & b & c)
        self.assertEqual(seven & (a | b | c), {226, 281, 608})
        self.assertTrue({226, 281, 608}.isdisjoint(five | six))
        self.assertFalse(four & five & six)
        # Even the best two frames settle only six of the remaining seven.
        self.assertEqual(max(sum(a in g or b in g for g in allowed[3:])
                             for a, b in combinations(e.POOL, 2)), 6)
        self.assertEqual(frozenset.intersection(*groups), {23162, 23163, 23164, 23180})


if __name__ == "__main__":
    unittest.main()

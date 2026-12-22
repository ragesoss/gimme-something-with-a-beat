# SPDX-License-Identifier: GPL-3.0-only
"""Choose one of two earlier bridge velocities after reading the tail."""

from fractions import Fraction as Q
import unittest

import adaptive_bridge as b
import calibration as c
from late_pair import observations
from transfer import samples


class LookBack(unittest.TestCase):
    def test_continuous_bounds(self):
        for band, lo, hi in ((b.WEAK, 4135, 5290), (b.FIRM, 4000, 5035)):
            grid = b.PLANS[band][-1]
            self.assertEqual((grid[0][0], grid[-1][0]), (lo, hi))
            self.assertTrue(all(a < z for (a, _), (z, _) in zip(grid, grid[1:])))
        bounds = b.certify()
        for frame, cut, _, _ in b.PLANS.values():
            self.assertGreater(bounds[frame], Q(cut, 1000))

    def test_two_requests_and_every_allowed_reply(self):
        self.assertEqual(b.FIRST, 59787)
        self.assertEqual(b.BUDGET, Q("1.17"))
        self.assertEqual(b.choose("1899.99"), b.WEAK)
        self.assertEqual(b.choose(1900), b.FIRM)
        for band, frame, recorded in ((b.WEAK, 48359, (1848, 718)), (b.FIRM, 31533, (1944, 4278))):
            for slot in range(1, 21):
                note = b.performance(slot, band == b.FIRM)
                self.assertLess(c.error(note, c.TARGET), 25)
                x, y = observations(note, (b.FIRST, frame))
                self.assertLess(abs(x-round(x)), Q(".499"))
                self.assertLess(abs(y-round(y)), Q(".499"))
                # Either coordinate can move by at most sqrt(2) times the RMS.
                for shift in (-2, 2):
                    self.assertEqual(b.choose(x+shift), band)
                # One radius for the report, one for the fit, plus arithmetic.
                self.assertTrue(b.confirms(c.TARGET, (x, y), band, 2*b.BUDGET+Q(".001")))
                for pair in ((round(x), round(y)), (x+Q("1.65"), y), (x-Q(".6"), y+Q("1.54"))):
                    calls = []

                    def sample(f):
                        calls.append(f)
                        return {b.FIRST: pair[0], frame: pair[1]}[f]

                    self.assertEqual(b.two(c.TARGET, sample), band)
                    self.assertEqual(calls, [b.FIRST, frame])
                if slot == 11:
                    base = (1 if band == b.WEAK else 3)*64800
                    self.assertEqual(tuple(samples("02-calibration.wav", [base+b.FIRST, base+frame])),
                                     recorded)
                    self.assertEqual((round(x), round(y)), recorded)

    def test_one_reply_does_not_settle_strength(self):
        for first in (1848, 1944):
            self.assertIsNone(b.two(c.TARGET, lambda f: first if f == b.FIRST else 10000))
        with self.assertRaises(ValueError):
            b.confirms(c.TARGET, (1848, 718), b.WEAK, -1)
        with self.assertRaises(ValueError):
            b.confirms(c.TARGET, (1848,), b.WEAK, 1)

    def test_same_path_at_larger_error(self):
        reply = {59787: Q("1849.065"), 48359: Q("720.086")}
        rival = (1026, b.WEAK[1], Q("-.0025"), (10000, Q("10078.6"), 10000), False)
        for note in (b.performance(19, False), rival):
            self.assertLess(c.error(note, c.TARGET), 25)
            pair = observations(note, tuple(reply))
            self.assertLess(sum((x-y)**2 for x, y in zip(pair, reply.values())), 2*Q("1.265")**2)
        self.assertIsNone(b.two(c.TARGET, reply.__getitem__, "1.27"))

    def test_wrong_branch(self):
        for note, frame, reply, case in (
                (c.FIRM[1], 48359, (1943, 707),
                 (940, b.FIRM[0], Q("-.0005"), (Q("10173.17055"), Q("10106.70915"),
                                               Q("10152.48")), False)),
                (c.SOFT[1], 31533, (1849, 4322),
                 (1035, b.WEAK[1], Q("-.001125"), (10000, Q("10093.2888"), Q("10120.5648")),
                  False))):
            self.assertNotEqual(b.PLANS[b.choose(reply[0])][0], frame)
            for history in (note, case):
                self.assertLess(c.error(history, c.TARGET), 25)
                pair = observations(history, (b.FIRST, frame))
                self.assertLess(sum((x-y)**2 for x, y in zip(pair, reply)), 2*Q(".99")**2)

    def test_interval_masks_and_distance(self):
        u = b.BOX
        a = [0, -2*u, u, -u, 2*u, u+1, -7*u]
        z = [0, 2*u, 2*u, -2*u, -2*u, u+1, u+5]
        low, high = b.limits(a, z)
        sets = []
        for i, (x, y) in enumerate(zip(a, z)):
            good = {k for k in range(b.STEPS+1)
                    if abs((b.STEPS-k)*x+k*y) <= b.STEPS*u}
            self.assertEqual(set(range(low[i], high[i]+1)), good)
            sets.append(good)
        for start, stop in ((0, 3), (3, 7)):
            rows = [(1 << (stop-start))-1]*len(a)
            b.prune(rows, low, high, start, stop)
            for i, mask in enumerate(rows):
                for j in range(start, stop):
                    self.assertEqual(bool(mask & (1 << (j-start))), not (sets[i] & sets[j]))
        self.assertTrue(b.close(-9, 2, 9, 2, 1))
        self.assertFalse(b.close(-9, 3, 9, 3, 1))
        self.assertTrue(b.close(2, 2, 2, 2, 1))
        self.assertFalse(b.close(8, 0, 3, 0, 1))
        self.assertFalse(b.close(3, 0, 8, 0, 1))

    def test_all_fixed_frames(self):
        self.assertEqual(b.FADE, 59808)
        self.assertEqual(b.fixed(), (60000**2, 2630))


if __name__ == "__main__":
    unittest.main()

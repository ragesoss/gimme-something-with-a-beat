# SPDX-License-Identifier: GPL-3.0-only
"""Two bridge measurements with no going back."""

from fractions import Fraction as Q
import unittest

import calibration as c
import forward_bridge as b
import forward_rivals as r
from late_pair import observations


class Forward(unittest.TestCase):
    def test_all_later_choices(self):
        self.assertEqual(r.verify(), (59998, 32159, 59977))

    def test_continuous_bounds_and_first_errors(self):
        self.assertEqual(b.certify(), (28, 120))

    def test_readings(self):
        for firm, band, example in ((False, b.WEAK, (-3716, -1733)),
                                    (True, b.FIRM, (-3681, -1819))):
            for slot in range(1, 21):
                pair = observations(b.performance(slot, firm), b.FRAMES)
                rounded = tuple(map(round, pair))
                if slot == 11:
                    self.assertEqual(rounded, example)
                self.assertEqual(b.read(c.TARGET, pair), band)
                self.assertEqual(b.read(c.TARGET, rounded), band)
        for counts, pair, rms in (((), (0, 0), 1), (c.TARGET, (0,), 1), (c.TARGET, (0, 0), -1)):
            with self.assertRaises(ValueError):
                b.read(counts, pair, rms)

    def test_common_reply(self):
        reply = r.final_pair(b.FIRST, 17, Q(".824222"))
        self.assertEqual(tuple(round(float(v), 6) for v in reply), (-3714.655871, -1733.96444))
        self.assertIsNone(b.read(c.TARGET, reply, "1.020"))
        truth = observations(b.performance(17, False), b.FRAMES)
        rival = (Q("1030.653657"), b.WEAK[1], Q("-.0012261032"),
                 (10000, Q("10094.906627"), Q("10115.967843")), False)
        other = observations(rival, b.FRAMES)
        self.assertEqual(tuple(round(float(v), 6) for v in other), (-3713.83165, -1735.147912))
        for pair in (truth, other):
            squared = sum((x-y)**2 for x, y in zip(pair, reply))
            self.assertLess(2*b.LOW**2, squared)
            self.assertLess(squared, 2*b.HIGH**2)

    def test_same_first_reply_in_all_three_examples(self):
        for frame, second, bound, t, d, mid, high in (
                (59976, "-1572.070965", ".858", "1035", "0", "10090.2567", "10133.5594"),
                (59977, "-1733.964440", "1.020", "1030.653657", "-.0012261032",
                 "10094.906627", "10115.967843"),
                (59978, "-1872.294579", ".810", "1032", "-.002", "10093.2499", "10107.0514")):
            other = Q(t), b.WEAK[1], Q(d), (10000, Q(mid), Q(high)), False
            for note in (b.performance(17, False), other):
                self.assertLess(c.error(note, c.TARGET), 25)
                x, y = observations(note, (b.FIRST, frame))
                squared = (x+Q("3714.655871"))**2+(y-Q(second))**2
                self.assertLess(squared, 2*(Q(bound)-Q(".00001"))**2)

    def test_first_reply_is_fixed(self):
        u = r.UNIT
        self.assertTrue(r.fits(-2*u, 0, 2*u, 0, u))
        self.assertTrue(r.fits(0, 2*u, 0, 2*u, u))
        self.assertFalse(r.fits(0, 2*u, 0, 2*u, 0))
        self.assertTrue(r.fits(-2*u, 2*u, 2*u, 2*u, u))
        self.assertFalse(r.fits(-2*u, 3*u, 2*u, 3*u, u))
        a = [-u, 0]
        z = [u, 0]
        # Two endpoints can work separately without covering a whole interval.
        self.assertEqual(r.remaining([(a, a), (z, z)], 0, -u, [1], end=u), [1])
        self.assertEqual(r.remaining([(a, z)], 0, -u, [1], end=u), [])

    def test_shifted_first_intervals(self):
        starts = ((-3, 1), (0, 2), (-4, -4), (3, -3))
        ends = ((0, 7), (-1, -1), (7, 7), (5, -4), (-3, 5))
        first = r.old.limits(*zip(*starts), limit=1)
        low, high = r.old.limits(*zip(*ends), limit=2)
        rows = [(1 << len(ends))-1]*len(starts)
        r.old.prune(rows, low, high, 0, len(ends), first=first)
        n = r.old.STEPS
        for i, (a, b) in enumerate(starts):
            for j, (x, y) in enumerate(ends):
                shared = any(abs(a*(n-k)+b*k) <= n and abs(x*(n-k)+y*k) <= 2*n
                             for k in range(n+1))
                self.assertEqual(bool(rows[i] & (1 << j)), not shared)


if __name__ == "__main__":
    unittest.main()

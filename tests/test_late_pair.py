# SPDX-License-Identifier: GPL-3.0-only
"""Two late readings, including explicit rivals for other second frames."""

from fractions import Fraction as Q
import unittest

import before
import calibration as c
import late_pair as p
from transfer import dot, samples


class LatePair(unittest.TestCase):
    def test_continuous_exclusions(self):
        boxes = {}
        for frame, row, start, stop, grid in p.boxes():
            self.assertTrue(all(a < b for (a, _), (b, _) in zip(grid, grid[1:])))
            boxes[frame, row] = start, stop, grid[0][0], grid[-1][0]
        for frame, (weak, firm) in p.BANDS.items():
            self.assertEqual(boxes[frame, weak], (900, 1100, 4135, 5290))
            self.assertEqual(boxes[frame, firm], (900, 1100, 4000, 5035))
        self.assertEqual(boxes[p.SECOND, p.LATE], (900, 1030, 4000, 4135))
        self.assertEqual(boxes[p.SECOND, p.EARLY], (960, 1100, 5035, 5290))
        bounds = p.certify()
        self.assertEqual(len(bounds), 8)
        for _, (cut, _) in boxes:
            self.assertGreater(bounds[cut], Q(cut, 1000))

    def test_score_order_and_long_delay(self):
        spread, gamma = Q("-.0027"), Q("4.821")
        hit = (15671, 11228, 16040)
        extra = p.FIRST, p.SECOND
        rows = tuple(row for _, row in p.BANDS[p.SECOND])
        grid = before.weighted_series(1, spread, gamma, 24*990, 24*100, 2, rows, extra=extra)
        for i in (0, 451, 1200):
            for rise in (False, True):
                case = (990+Q(i, 12), gamma, spread, hit, rise)
                values = p.observations(case, c.FRAMES+extra)
                for j, row in enumerate(rows):
                    start = 3*(len(rows)*rise+j)
                    score = Q(dot(grid[i][start:start+3], hit), c.FIXED)
                    self.assertLess(abs(score-dot(row, values)), Q(c.UNIT, 10**8))
        for frames in ((), (25000, p.SECOND), (p.FIRST, 60000)):
            with self.assertRaises(ValueError):
                before.weighted_series(1, spread, gamma, 21600, 240, 2, rows, extra=frames)
        with self.assertRaises(ValueError):
            c.lower(1, (250000,)*16, 900, 910, 4000, 4135, 1, extra=extra)

    def test_forty_notes(self):
        self.assertEqual((p.FIRST, p.SECOND), (31667, 59785))
        for firm, band, time in ((False, p.WEAK, (1030, 1100)), (True, p.FIRM, (900, 960))):
            for slot in range(1, 21):
                case = p.performance(slot, firm)
                self.assertLess(c.error(case, c.TARGET), 25)
                for second in p.BANDS:
                    pair = p.observations(case, (p.FIRST, second))
                    answer = p.read(c.TARGET, pair, "0.000001", second=second)
                    self.assertEqual(answer[0], band)
                    if second != p.SECOND:
                        continue
                    # Twice the moving radius, plus propagation error.
                    self.assertEqual(p.read(c.TARGET, pair, "0.161"), (band, time))
                    self.assertEqual(p.read(c.TARGET, pair, "1.461")[0], band)
                    rounded = tuple(map(round, pair))
                    self.assertLess(max(abs(x-y) for x, y in zip(pair, rounded)), Q(".499"))
                    self.assertEqual(p.read(c.TARGET, rounded, "1.13")[0], band)
                    if slot == 11:
                        base = (3 if firm else 1)*64800
                        wav = samples("02-calibration.wav", [base+p.FIRST, base+second])
                        self.assertEqual(tuple(wav), rounded)
                        self.assertEqual(rounded, (-3030, 1632) if firm else (-3055, 1561))

    def test_common_integer_reply(self):
        self.assertGreater(p.OTHER[1], p.WEAK[1])
        for note in (p.performance(20, False), p.OTHER):
            self.assertLess(c.error(note, c.TARGET), 25)
            sq = sum((x-y)**2 for x, y in zip(p.observations(note), p.SHARED))
            self.assertLess(sq, 2*Q(".909")**2)
        self.assertEqual(p.read(c.TARGET, p.SHARED, ".91")[0], (4, p.FIRM[1]))

    def test_rounding_the_displayed_strike(self):
        hit = tuple(map(Q, ("10006.6254", "10047.8697", "10151.8005")))
        case = (1087, p.WEAK[1], Q(".00025"), hit, False)
        self.assertLess(c.error(case, c.TARGET), Q("24.88"))
        frames = p.FIRST, 59783, p.SECOND
        x, y, z = (a-b for a, b in zip(p.observations(case, frames),
                                        p.observations(c.SOFT[1], frames)))
        self.assertLess(max(abs(x), abs(y)), Q(".00002"))
        self.assertLess(abs(z-Q("6.767")), Q(".001"))

    def test_frame_coverage(self):
        self.assertEqual(c.SOFT[1], p.performance(11, False))
        for pair in p.s.brackets():
            self.assertTrue(all(case[1] > p.WEAK[1] for case in pair))
        for a, b in p.strikes():
            self.assertEqual(a[:3], b[:3])
            self.assertEqual(a[1], p.WEAK[1])
            self.assertFalse(a[4] or b[4])
        remaining = p.unresolved()
        self.assertEqual((len(remaining), min(remaining), max(remaining)), (144, 58284, 59978))
        self.assertEqual(remaining.intersection(range(59760, 59808)), set(p.BANDS))
        self.assertEqual(set(p.BANDS), {59784, 59785, 59786})

    def test_inputs(self):
        for args in ((c.TARGET[:-1], p.SHARED, 0), (c.TARGET, (0,), 0), (c.TARGET, p.SHARED, -1)):
            with self.assertRaises(ValueError):
                p.read(*args)
        with self.assertRaises(ValueError):
            p.read(c.TARGET, p.SHARED, second=59783)


if __name__ == "__main__":
    unittest.main()

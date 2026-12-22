# SPDX-License-Identifier: GPL-3.0-only
"""Study 2i. Cleaner readings share one budget separate from the ordinary one."""

from fractions import Fraction as Q
from math import sqrt
import unittest

import before
import calibration as c
import sparse_reads as s
import variation as v
from transfer import dot, samples


class SparseReads(unittest.TestCase):
    def test_regions_and_cuts(self):
        boxes = {row: (a, b, interval, grid[0][0], grid[-1][0])
                 for row, a, b, interval, grid in s.boxes()}
        full = (-4, 4)
        self.assertEqual(boxes[s.CEILING], (900, 1100, full, 5290, 12000))
        self.assertEqual(boxes[s.LATE], (900, 1030, full, 4000, 5290))
        self.assertEqual(boxes[s.EARLY], (960, 1100, full, 4000, 5290))
        self.assertEqual(boxes[s.LIGHT], (900, 1100, full, 4135, 5290))
        self.assertEqual(boxes[s.LONG], (910, 1100, full, 4000, 5035))
        self.assertEqual(boxes[s.SHORT], (900, 910, full, 4000, 4980))
        for row, span in zip(s.STRONG_ROWS[2:], ((-4, 1), (1, 2), (2, 4))):
            self.assertEqual(boxes[row], (900, 910, span, 4980, 5035))
        self.assertEqual(set(s.certify()), set(s.CUT))

    def test_split_and_budgets(self):
        for row, cut in s.CUT.items():
            w, b = s.split(row)
            full = tuple(c.TARGET[j] for j in s.INDICES)
            self.assertEqual(dot(row[0], c.TARGET), dot(w, c.TARGET)+dot(b, full))
            for firm in (False, True):
                clean = v.inspect(v.performance(20, firm))
                for n in range(max(2, len(b)), 4):
                    y = tuple(clean[j] for j in s.INDICES[:n])
                    highest = (dot(w, c.TARGET)+dot(b, y)
                               +25*sqrt(14*dot(w, w))+5*sqrt(n*dot(b, b)))
                    self.assertEqual(s.excludes(row, c.TARGET, y), highest/c.UNIT < cut)
        with self.assertRaises(ValueError):
            s.read(c.TARGET, (100,))
        with self.assertRaises(ValueError):
            s.read(c.TARGET[:12], (100, 101))
        with self.assertRaises(ValueError):
            c.lower(1, s.LOW[0], 900, 910, 4980, 5035, 1, offsets=(0, 0, 0, 0))

    def test_forty_clean_reports(self):
        self.assertEqual(s.FRAMES, (10432, 32550, 55350))
        for firm, time, band in ((False, (1030, 1100), s.WEAK), (True, (900, 960), s.FIRM)):
            for slot in range(1, 21):
                note = v.performance(slot, firm)
                y = tuple(v.inspect(note)[i] for i in s.INDICES)
                self.assertEqual(s.read(c.TARGET, y[:2]), (time, (4, Q("5.29"))))
                self.assertEqual(s.read(c.TARGET, y), (time, band))
                if slot == 11:
                    base = (3 if firm else 1)*64800
                    wav = samples("02-calibration.wav", [base+i for i in s.FRAMES])
                    self.assertEqual(tuple(wav), y)

    def test_segment_boundaries(self):
        for case in (c.SOFT[1], next(s.rivals()), next(s.brackets())[0]):
            x = list(s.trace(case))
            self.assertEqual(len(x), s.LENGTH)
            self.assertEqual(x[0], 0)
            t = 24*case[0]
            frames = (1, 239, 240, 241, t-1, t, t+1, t+240, 42000, 59999)
            for i, exact in zip(frames, before.trajectory(case, frames)):
                self.assertLess(abs(x[i]-exact), c.FIXED//10**12)

    def test_any_single_frame(self):
        for left, right in s.brackets():
            self.assertEqual(left[:3], right[:3])
            self.assertEqual(left[0], 999)
            self.assertFalse(left[4] or right[4])
        self.assertEqual(list(s.single()), [18816, 5437, 2421, 768, 315, 20, 1, 0])

    def test_all_ordered_pairs(self):
        self.assertEqual(len(list(s.rivals())), 67)
        for case in s.rivals():
            self.assertGreater(case[1], s.WEAK[1])
            self.assertLess(case[1], s.FIRM[0])
        self.assertEqual(s.cover_pairs(), 3600000000)


if __name__ == "__main__":
    unittest.main()

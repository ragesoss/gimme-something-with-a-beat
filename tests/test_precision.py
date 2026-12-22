# SPDX-License-Identifier: GPL-3.0-only
"""Quantities and error allowances for fixed subsets of the fourteen frames."""

import json
from pathlib import Path
import unittest

import calibration as c
import precision as p
from variation import performance


class Precision(unittest.TestCase):
    def test_certificates(self):
        for goal, idx in p.SCORES:
            regions = p.regions(goal, len(idx))
            half = len(regions)//2
            for early, cells in enumerate((regions[:half], regions[half:])):
                start, stop = {
                    "side": [(900, 1000), (1000, 1100)],
                    "time": [(900, 1030), (960, 1100)],
                    "band": [(900, 1100), (900, 1100)],
                }[goal][early]
                g0, g1 = [(4135, 5290), (4000, 5035)][early] if goal == "band" else (4000, 5290)
                for left, right, grid in cells:
                    self.assertEqual(left, start)
                    self.assertGreater(right, left)
                    self.assertEqual((grid[0][0], grid[-1][0]), (g0, g1))
                    self.assertTrue(all(a < b for (a, _), (b, _) in zip(grid, grid[1:])))
                    start = right
                self.assertEqual(start, stop)
        self.assertEqual(p.certify(), 14)

    def test_exact_pairs(self):
        self.assertEqual(p.perfect_pairs(), set())
        self.assertEqual(p.perfect_pairs(rounded=True), set())
        # A chord through zero alone does not verify a strict enclosure.
        self.assertFalse(p.surrounds([(c.FIXED, 0), (-c.FIXED, 0), (0, c.FIXED)], 0, 1))

    def test_chronological_count_order(self):
        self.assertEqual(p.schedule("side", 3), (10432, 32550, 38250))
        self.assertEqual(p.schedule("band", 3), p.s.FRAMES)
        self.assertEqual(p.read("side", c.TARGET, (7811, -6361, 5682), 25), "L")
        self.assertEqual(p.read("band", c.TARGET, (7922, -6279, -47), "5.00"), "E")
        with self.assertRaises(ValueError):
            p.schedule("band", 2)
        with self.assertRaises(ValueError):
            p.read("time", c.TARGET, (1, 2), -1)
        with self.assertRaises(ValueError):
            p.read("side", c.TARGET[:-1], (1, 2), 25)
        self.assertIsNone(p.read("time", c.TARGET, (7811, -6361, 5682), 100))

    def test_all_forty_and_all_fixed_subsets(self):
        for j in range(1, 21):
            for i in (-j, j):
                case = performance(j, i > 0)
                self.assertLess(c.error(case, c.TARGET), 25)
                self.assertLess(c.error(case, p.report(i)), .5)
        for goal, best, lower, upper in (("side", 3, 2673, 2754), ("time", 5, 1654, 1724),
                                         ("band", 6, 747, 758)):
            bounds = p.ceilings(goal)
            self.assertEqual(bounds[best-1], upper)
            self.assertLess(max(bounds[:best-1]+bounds[best:]), lower)
            self.assertEqual(p.tolerance(goal, best), lower)
        other = p.ceilings("side", p.schedule("side", 3))
        self.assertEqual(max(other), 2609)
        self.assertEqual(other[2], 2339)

    def test_any_allowed_replies(self):
        for goal, best, lower, upper in (("side", 3, 13357, 13838), ("time", 5, 8366, 8770),
                                         ("band", 6, 3844, 3907)):
            bounds = p.ceilings(goal, moving=True)
            self.assertEqual(bounds[best-1], upper)
            self.assertLess(max(bounds[:best-1]+bounds[best:]), lower)
            self.assertEqual(p.tolerance(goal, best, moving=True), lower)
        # Rounding of the fixed reports is unambiguous even after propagation.
        for j in range(1, 21):
            for slot in (-j, j):
                for x, y in zip(p.ideal(slot), p.report(slot)):
                    self.assertLess(abs(x-c.FIXED*y)*10000, 4999*c.FIXED)

    def test_listening_room(self):
        page = (Path(p.__file__).parent/"listen.html").read_text(encoding="utf-8")
        table = json.loads(page.split("const precisionTable = ", 1)[1].split(";", 1)[0])
        for goal in p.GOALS:
            hi = p.ceilings(goal)
            moving_hi = p.ceilings(goal, moving=True)
            for n in range(2, 15):
                if goal == "band" and n == 2:
                    self.assertIsNone(table[goal][0])
                    continue
                frames = p.schedule(goal, n)
                self.assertEqual(len(set(frames)), n)
                self.assertEqual(table[goal][n-2], [p.tolerance(goal, n), hi[n-1], list(frames),
                                                    p.tolerance(goal, n, moving=True), moving_hi[n-1]])


if __name__ == "__main__":
    unittest.main()

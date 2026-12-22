# SPDX-License-Identifier: GPL-3.0-only
"""Transfer a damping constraint between independent strikes."""

from fractions import Fraction as Q
import unittest

import calibration as c
from before import FIXED, FRAMES, PAIR, predictions, weighted_series
from transfer import dot, samples


class Calibration(unittest.TestCase):
    def test_all_exclusions(self):
        boxes = {(i, w): (a, b, grid[0][0], grid[-1][0])
                 for i, w, a, b, grid in c.checks()}
        for i in (0, 2, 3):
            self.assertEqual(boxes[i, c.PROFILE], (900, 1100, 4000, 12000))
        self.assertEqual(boxes[1, c.LOW], (900, 1100, 4045, 12000))
        self.assertEqual(boxes[1, c.HIGH], (900, 1100, 4000, 5125))
        self.assertEqual(boxes[1, c.AFTER], (900, 1010, 4000, 4095))
        self.assertEqual(boxes[1, c.LATER], (900, 1000, 4000, 4135))
        self.assertEqual(boxes[1, c.BEFORE], (990, 1100, 5075, 12000))
        self.assertEqual(boxes[1, c.EARLIER], (1000, 1100, 4985, 12000))
        certified = c.certify()
        self.assertEqual(set(certified), set(boxes))
        for (_, row), bound in certified.items():
            self.assertGreater(bound, c.CUT[row])

    def test_both_laws_inside_a_box(self):
        # A single strike with a separate propagation for each of the 14 readings.
        spread, gamma = Q("0.0017"), Q("5.271")
        hit = (14352, 11428, 16341)
        scores = (c.LOW, c.BEFORE, c.PROFILE)
        grid = weighted_series(1, spread, gamma, 24*990, 24*110, 5, scores)
        for i in (0, 137, 528):
            for rise in (False, True):
                case = (990+Q(5*i, 24), gamma, spread, hit, rise)
                raw = predictions(case, PAIR)
                for j, w in enumerate(scores):
                    start = 3*(len(scores)*rise+j)
                    gap = dot(grid[i][start:start+3], hit)-dot(w, raw)
                    self.assertLess(abs(gap), c.UNIT*FIXED//10**8)
        with self.assertRaises(ValueError):
            next(c.controls(1, c.LOW, 900, 1100, 4045, 4500, 7))

    def test_two_albums(self):
        self.assertEqual(c.locate(c.TARGET), (900, 1100))
        self.assertEqual(c.TARGET, c.midpoint_counts(c.SOFT[1], c.FIRM[1]))
        for i, (album, ref, biased) in enumerate(((c.SOFT, c.WEAK, c.PLUS),
                                                 (c.FIRM, c.STRONG, c.MINUS))):
            self.assertEqual(album[0][1], album[1][1])
            self.assertLess(c.error(album[0], ref), .35)
            self.assertLess(c.error(album[0], biased), 24)
            self.assertLess(c.error(album[1], c.TARGET), 24.87)
            prior = c.learn(ref, 5)
            self.assertEqual(prior, c.learn(biased, 25))
            self.assertEqual(prior, ((4, Q("4.045")), (Q("5.125"), 12))[i])
            for drift in (0, "0.05"):
                self.assertEqual(c.locate(c.TARGET, prior, drift), ((1010, 1100), (900, 990))[i])
            self.assertEqual(c.locate(c.TARGET, prior, ("0.09", "0.14")[i]),
                             ((1000, 1100), (900, 1000))[i])
            for j, case in enumerate(album):
                wav = samples("02-calibration.wav", [f+(2*i+j)*64800 for f in FRAMES])
                exact = predictions(case, PAIR)
                self.assertLess(max(abs(v/FIXED-y) for v, y in zip(exact, wav)), .501)
                if not j:
                    self.assertEqual(tuple(wav), ref)

    def test_change_sides(self):
        for i, ((ref, target), counts) in enumerate(zip(c.DRIFT, (c.WEAK, c.STRONG))):
            self.assertLess(c.error(ref, counts), 5)
            self.assertLess(c.error(target, c.TARGET), 25)
            self.assertEqual(target[0], 1000)
            shift = (2*i-1)*Q("0.01")
            self.assertLess(c.error((1000+shift, *target[1:]), c.TARGET), 25)
            drift = abs(target[1]-ref[1])
            self.assertEqual(drift, (Q("0.10"), Q("0.16"))[i])
            self.assertEqual(c.locate(c.TARGET, c.learn(counts, 5), drift), (900, 1100))

    def test_uninformative_reference_and_larger_errors(self):
        y = c.midpoint_counts(*c.OTHER)
        self.assertEqual(c.learn(y, 25), (4, 12))
        for i, album in enumerate((c.SOFT, c.FIRM)):
            self.assertLess(c.error(c.OTHER[i], y), 22.45)
            self.assertEqual(c.OTHER[i][1], album[1][1])
            ref = (c.WEAK, c.STRONG)[i]
            self.assertEqual(c.learn(ref, 25), (4, 12))
            on_beat = c.BEAT[i]
            alternate = (album[0][0], on_beat[1], *album[0][2:])
            self.assertLess(c.error(alternate, ref), 24)
            self.assertLess(c.error(on_beat, c.TARGET), 25)

    def test_inputs(self):
        with self.assertRaises(ValueError):
            c.learn(c.WEAK[:12], 5)
        with self.assertRaises(ValueError):
            c.locate(c.TARGET, drift="-0.01")
        with self.assertRaises(ValueError):
            c.locate(c.TARGET, (5, 4))
        with self.assertRaises(ValueError):
            c.learn(c.STRONG, -1)


if __name__ == "__main__":
    unittest.main()

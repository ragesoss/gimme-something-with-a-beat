# SPDX-License-Identifier: GPL-3.0-only
"""The two inverse questions and the bridge-versus-string ambiguity."""

from fractions import Fraction as Q
from math import cos, pi, sqrt
from pathlib import Path
import unittest
import wave

import bridge
import damped as d
from dominance import combine, dot, duals, norm


class Inverse(unittest.TestCase):
    def test_unequal_springs(self):
        p = (1, 8, 43, 256, 669, 2568, 4467, 8128, 10812)
        gamma, beta, strings = d.recover(p)
        self.assertEqual((gamma, beta, strings), (8, 12, ((11, 4), (7, 1), (13, 9))))
        # Check the original determinant at nine points, enough for degree eight.
        for s in range(9):
            z = s*s
            a, b, c = z+11+8*s, z+7, z+13
            value = (z+12)*a*b*c - 4*b*c - a*c - 9*a*b
            self.assertEqual(value, sum(x*s**(8-i) for i, x in enumerate(p)))

    def test_degenerate_inverse(self):
        with self.assertRaises(ValueError):
            d.recover((1, 0, 43, 0, 669, 0, 4467, 0, 10812))
        # U=(z+7)^2, R=(z+12)U-10(z+7), P=(z+11)R-4U.
        with self.assertRaisesRegex(ValueError, "distinct"):
            d.recover((1, 8, 37, 208, 489, 1656, 2739, 4144, 5502))

    def test_equal_tails_even_with_a_common_past(self):
        # A starts with all three kicks equal, B with only its middle moving.
        # Continue the same state freely into the past for two samples.
        for g in (4, 8, Q(23, 2)):
            for back in (2850, 5699):
                a = d.rows("A bridge", g, back)
                b = d.rows("B middle", g, back)
                for x, y in zip(a, b):
                    self.assertLess(abs(sum(x[4:7])-sqrt(3)*y[5])/d.SCALE, 6e-10)

    def test_free_transition_against_four_cosines(self):
        for label in ("A low", "B middle"):
            model, _ = d.LABELS[label]
            for j in range(3):
                strike = tuple(int(i == j) for i in range(3))
                weights = bridge.coefficients(model, strike)
                for k, row in enumerate(d.rows(label, 0, 2*d.HOP)):
                    t = (-2 if k == 0 else k-1)*d.HOP/d.RATE
                    theory = sum(c*cos(2*pi*f*t) for c, f in zip(weights, bridge.pitches(model)))
                    self.assertLess(abs(row[4+j]/d.SCALE-theory), 1.1e-10)


class Listening(unittest.TestCase):
    def test_same_opening_and_separate_decisions(self):
        path = Path(d.__file__).parent/"audio"/"02-damper.wav"
        with wave.open(str(path), "rb") as f:
            openings = []
            for k in range(7):
                f.setpos(k*(d.LENGTH+d.RATE//5))
                openings.append(f.readframes(d.RATE+1))
            self.assertEqual(len(set(openings)), 1)
        records = [d.readings(i+1) for i in range(7)]
        # A rejection at 27 across twelve also excludes 25 across thirteen.
        self.assertGreater(12*27**2, 13*25**2)
        for label in d.LABELS:
            fits, _ = d.classify(label, records, rms=27)
            expected = {i for i, c in enumerate(d.CLIPS) if c == label}
            if label == "A bridge":
                expected.add(4)
            self.assertEqual(fits, expected)
            g = 0 if label == d.RING else 8
            for i in fits:
                self.assertLess(d.Interval(label, g, g).bounds(records[i])[1]**2, 12*Q(1, 4))

    def test_one_frame_changes_the_answer(self):
        page = (Path(d.__file__).parent/"listen.html").read_text(encoding="utf-8")
        for before, first, possible, error in (
            (0, 48, True, 0.225), (5700, -33, True, 5.904),
            (5699, 617, False, 91.546), (2850, 8135, False, 387.848),
        ):
            y = d.readings(5, before)
            self.assertEqual(y[0], first)
            self.assertTrue(d.classify("B middle", [y], before)[0])
            self.assertEqual(bool(d.classify("A bridge", [y], before)[0]), possible)
            self.assertIn(f'<option value="{before}">', page)
            text = "Both explanations" if possible else "Only the middle string of B"
            self.assertIn(f"{before}: '"+(str(first).replace("-", "−")+" counts · " if before else "")+text, page)
            a, b = d.Interval("A bridge", 8, 8, before).bounds(y)
            for limit in (a, b):
                self.assertLess(abs(float(limit)/sqrt(len(y))-error), 0.001)

    def test_off_grid_strengths_and_independent_fits(self):
        y = d.readings(5, 5699)
        for label in ("B middle", "A bridge", "B high", "A low"):
            box = d.Interval(label, Q(63, 8), Q(65, 8), 5699)
            for g in (Q(63, 8), Q(799, 100), Q(81, 10)):
                cols = [tuple(x/d.SCALE for x in col) for col in zip(*d.rows(label, g, 5699))]
                fit = combine(cols, [dot(w, y) for w in duals(cols)])
                residual = norm([x-z for x, z in zip(fit, y)])
                for interval in (box, d.Interval(label, g, g, 5699)):
                    lo, hi = interval.bounds(y)
                    self.assertLess(lo, residual)
                    self.assertLess(residual, hi)

    def test_no_silent_assumptions(self):
        with self.assertRaises(ValueError):
            d.readings(5, 5701)
        with self.assertRaises(ValueError):
            d.transition(bridge.B, 1, 8, -1)
        with self.assertRaises(ValueError):
            d.Interval("B middle", 3, 12)
        with self.assertRaises(ValueError):
            d.classify("A bridge", [d.readings(5, 2850)])
        # Only a fit at 8 is used to accept. Data requiring another
        # strength must cause abstention rather than a false rejection.
        data = [round(10000*row[4]/d.SCALE) for row in d.rows("A low", 7)]
        with self.assertRaisesRegex(ValueError, "unresolved"):
            d.classify("A low", [data], rms=1)


if __name__ == "__main__":
    unittest.main()

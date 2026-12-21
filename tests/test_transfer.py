# SPDX-License-Identifier: GPL-3.0-only
"""Forty-sample calibration and the tuning information lost on projection."""

from fractions import Fraction as Q
from itertools import product
from math import cos, factorial, sin, tau
import unittest

import bridge
import joint
import transfer as t


def relation(c):
    """Normal to the space of nine samples, in time order."""
    return (1, *reversed(c[1:]), 2*c[0], *c[1:], 1)


class CalibrationTests(unittest.TestCase):
    def test_trigonometric_slack(self):
        self.assertLess(Q("1.54")**19/factorial(19) + Q("5e-14") + Q("1e-15"), t.TOL)
        for hop in (t.HOP, t.TARGET_HOP):
            for offset in range(-t.HZ, t.HZ+1, 157):
                got = t.sine(offset, hop)
                self.assertIsInstance(got, Q)
                angle = tau*offset*hop/(t.HZ*t.RATE)
                self.assertLess(abs(float(got)-sin(angle)), float(t.TOL))
        with self.assertRaises(ValueError):
            t.sine(10_001, t.HOP)

    def test_four_bands_from_room_samples(self):
        rows = t.takes()
        fit = t.calibrate(rows)
        bands = fit.brackets()
        self.assertEqual(bands, ((-8374, -8372), (-2247, -2238), (2238, 2245), (8352, 8361)))
        for r in rows:
            self.assertEqual(t.dot(relation(fit.coefficients), r), 0)
        for (a, b), frequency in zip(bands, bridge.pitches(bridge.A)):
            self.assertEqual(fit.sign(a)*fit.sign(b), -1)
            self.assertLess(a, (frequency-440)*t.HZ)
            self.assertLess((frequency-440)*t.HZ, b)
        self.assertEqual(t.calibrate(rows[::-1]).brackets(), bands)

    def test_unseen_tuning_and_arbitrary_phase(self):
        # No bridge, no hammer constraint and no common microphone.
        notes = (439.28, 439.693, 440.19, 440.81)
        rows = []
        for i in range(4):
            row = []
            for k in range(-4, 5):
                row.append(round(sum((5000 if i == j else 230)*cos(
                    tau*hz*k*t.HOP/t.RATE + (j-i)/3 + 0.19*i)
                    for j, hz in enumerate(notes))))
            rows.append(row)
        bands = t.calibrate(rows).brackets()
        for (a, b), hz in zip(bands, notes):
            self.assertLess(a, (hz-440)*t.HZ)
            self.assertLess((hz-440)*t.HZ, b)

    def test_inadequate_rows_and_more_sample_error(self):
        with self.assertRaises(t.Unresolved):
            t.calibrate(t.takes((1, 2, 3, 4)))
        with self.assertRaises(t.Unresolved):
            t.calibrate(t.takes((1, 1, 2, 5)))
        with self.assertRaises(t.Unresolved):
            t.calibrate(t.takes(), error=300)
        for error, expected in ((8, True), (16, False)):
            bands = t.calibrate(t.takes(), error).brackets()
            self.assertEqual(max(t.drift_bounds(bands, 500)) < 24, expected)


class PairTests(unittest.TestCase):
    def test_identical_observations_and_drift_costs(self):
        self.assertEqual([t.target(i) for i in (1, 2, 3)], [(-12, -12, 12, 12)]*3)
        bands = t.calibrate(t.takes()).brackets()
        self.assertEqual(t.witness_cost(bands, *t.SEPARATE), (990, 498))
        self.assertEqual(t.witness_cost(bands, *t.SHARED), (680, 568))
        for rho, upper in ((0, "20.286"), (500, "23.043"), (660, "23.978")):
            limits = t.drift_bounds(bands, rho)
            self.assertLess(max(limits), Q(upper))
        self.assertGreater(max(t.drift_bounds(bands, 500, independent=True)), 24)
        with self.assertRaises(t.Unresolved):
            t.drift_bounds(bands, 1500)

    def test_pair_witnesses_in_the_time_domain(self):
        # Solve for the two signed sine weights from the raw positive samples.
        # This uses neither the generator nor the proof's amplitude formula.
        for small, large in (t.SEPARATE, t.SHARED, (2350, Q("8936.3"))):
            lo, hi = t.pair_interval((small, small), (large, large))
            self.assertGreater(lo, 24)
            a, b = [tau*(440-float(x)/t.HZ)*t.TARGET_HOP/t.RATE for x in (small, large)]
            det = sin(a)*sin(3*b)-sin(b)*sin(3*a)
            scale = 24/float(lo)
            near, far = 12-scale/2, 12+scale/2
            x = (near*sin(3*b)-far*sin(b))/det
            y = (far*sin(a)-near*sin(3*a))/det
            self.assertLess(abs(x)+abs(y), t.M)
            self.assertLess(float(hi-lo), 1e-7)
            self.assertEqual([round(x*sin(k*a)+y*sin(k*b)) for k in (-3, -1, 1, 3)],
                             [-12, -12, 12, 12])

    def test_pair_rule_against_the_filter_envelope(self):
        for offsets in ((1100, 1600, 3000, 9600), (2240, 2250, 8360, 8370),
                        (1200, 1200), (1100, 3200, 5600, 7700, 8000, 9950)):
            us = [sin(tau*t.TARGET_HOP*a/(t.HZ*t.RATE)) for a in offsets]
            def g(u):
                return 2*u*(1-2*u*u)

            # Exhaust slopes and intersections of the rising and falling
            # arms. The minimum of the envelope is at one such point.
            choices = [(p+s)/(g(p)+g(s)) for p in us for s in us]
            best = min(2*(t.M*max(abs(u-c*g(u)) for u in us)+0.5*(1+2*c))
                       for c in choices)
            pairs = [t.pair_interval((a, a), (b, b))
                     for a in offsets for b in offsets if a <= b]
            self.assertLessEqual(float(max(a for a, _ in pairs)), best)
            self.assertGreaterEqual(float(max(b for _, b in pairs)), best)


class JointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = t.takes()
        cls.fit = t.calibrate(cls.rows)
        cls.bands = cls.fit.brackets()
        cls.corners = list(joint.vertices(cls.fit))

    def test_all_sixteen_corners_are_feasible(self):
        self.assertEqual(len(set(self.corners)), 16)
        for v, signs in zip(self.corners, product((-1, 1), repeat=4)):
            normal = relation(v)
            self.assertLess(max(v), 0)
            for row, sign in zip(self.rows, signs):
                residual = t.dot(row, normal)
                self.assertEqual(residual, sign*t.EPS*sum(map(abs, normal)))
                exact = [x-sign*t.EPS*(1 if w > 0 else -1) for x, w in zip(row, normal)]
                self.assertEqual(t.dot(exact, normal), 0)
            for a, b in self.bands:
                values = [joint.evaluate(v, Q(u, t.HZ)) for u in (a, b)]
                self.assertLess(values[0]*values[1], 0)
                self.assertGreater(min(map(abs, values)), 16*self.fit.radius*t.TOL)

    def test_projection_is_strict_even_at_interior_points(self):
        # Check a chord through the polytope with actual roots. A linear
        # bound on their sum must stay above it all the way along the chord.
        limit, ceilings = joint.flat_sum(self.fit, self.bands)
        self.assertLess(limit, Q("1.061965"))
        for n in range(9):
            a = Q(n, 8)
            vertex = tuple(a*x+(1-a)*y for x, y in zip(self.corners[4], self.corners[7]))
            upper = -sum(joint.enclose_root(self.fit, vertex, band)[0]
                         for band in self.bands[:2])
            self.assertLess(upper, a*ceilings[4]+(1-a)*ceilings[7])
        impossible = -sum(joint.enclose_root(self.fit, self.corners[k], band)[1]
                          for k, band in zip((4, 7), self.bands[:2]))
        self.assertGreater(impossible, Q("1.062039"))

    def test_total_motion_threshold(self):
        limit, upper, n, capacity, real, separate = joint.check_threshold(self.fit)
        self.assertLess(limit+Q("0.06666"), Q("1.128625"))
        self.assertLess(upper, Q("23.9999996"))
        self.assertGreater(capacity, Q("24.00005"))
        self.assertLess(separate, Q("0.066591"))
        self.assertTrue(Q("0.06666") < real < Q("0.066668"))
        self.assertEqual(n, 1490)
        with self.assertRaises(t.Unresolved):
            joint.pair_ceiling(Q("1.12864"))


if __name__ == "__main__":
    unittest.main()

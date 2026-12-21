# SPDX-License-Identifier: GPL-3.0-only
"""Changing one loss amid four natural losses. Study 2d."""

from fractions import Fraction as Q
from math import cos, exp, pi, sin, sqrt
import unittest

import bridge
import fading as f
import spectra as sp
from dominance import combine, dot, duals, norm


class TwoSpectra(unittest.TestCase):
    def test_recover_without_telling_the_reader_the_rates(self):
        self.assertEqual(sp.recover(sp.BEFORE, sp.AFTER),
                         (2, (4, 12), ((2, 11, 4), (1, 7, 1), (3, 13, 9))))
        for s in range(-4, 5):
            a, b, c, d = [s*s+x*s+k for x, k in ((1, 7), (2, 11), (3, 13), (4, 12))]
            for poly, middle in ((sp.BEFORE, b), (sp.AFTER, b+2*s)):
                det = a*middle*c*d - middle*c - 4*a*c - 9*a*middle
                self.assertEqual(det, sum(x*s**(8-i) for i, x in enumerate(poly)))

    def test_wrong_direction_and_model(self):
        for after in (sp.BEFORE, sp.AFTER[1:], sp.AFTER[:-1]+(10813,),
                      (1, 12, 94, 466, 1746, 4630, 9387, 12289, 10812)):
            with self.assertRaises(ValueError):
                sp.recover(sp.BEFORE, after)
        with self.assertRaises(ValueError):
            sp.recover(sp.AFTER, sp.BEFORE)


def direct(loss, label, gamma, when, before):
    """Refit by QR in coordinates at contact, with one backwards row."""
    values = f.readings(loss, before)
    rows = [f.step(loss, label, 0, -before-when)[-1]]
    first = f.step(loss, label, gamma, f.HOP-when)
    hop = f.step(loss, label, gamma, f.HOP)
    for _ in f.LATE:
        rows.append(first[-1])
        first = f.multiply(first, hop)
    cols = [tuple(x/f.FIXED for x in col) for col in zip(*rows)]
    fitted = combine(cols, [dot(row, values) for row in duals(cols)])
    return norm([x-y for x, y in zip(values, fitted)])


class FadingBridge(unittest.TestCase):
    def test_uniform_loss_matches_free_modes(self):
        # The derivative of a uniformly damped sine for an initial velocity kick.
        for i in (0, 1, 2):
            weights = bridge.coefficients(bridge.A, tuple(int(k == i) for k in range(3)))
            for t in (-5400, 1, 5250):
                u = t/f.RATE
                rates = [sqrt((2*pi*x)**2-0.25) for x in bridge.pitches(bridge.A)]
                v = exp(-u/2)*sum(c*(cos(w*u)-sin(w*u)/(2*w)) for c, w in zip(weights, rates))
                actual = f.step(f.COMMON, f.BRIDGE, 0, t)[-1][i+4]/f.FIXED
                self.assertAlmostEqual(actual, v, places=11)

    def test_state_at_contact_and_time_cells(self):
        for loss in f.PROFILES:
            for gamma in (4, Q(33, 4), 12):
                sweep = f.earlier_rows(loss, gamma, f.PROBE)
                for i in (0, 37, f.CELLS-1):
                    offset = Q(f.HALF*(2*i+1-f.CELLS), f.CELLS)
                    row = f.prior(loss, f.BRIDGE, gamma, f.PROBE, offset)
                    self.assertLessEqual(max(abs(x-y) for x, y in zip(sweep[i], row)), 1)
                    lo, hi = f.fit(loss, f.BRIDGE, gamma, f.PROBE, offset)
                    err = direct(loss, f.BRIDGE, gamma, offset, f.PROBE)
                    self.assertLess(lo, err)
                    self.assertLess(err, hi)

    def test_old_earlier_count_can_fail(self):
        self.assertGreater(f.reject_bridge(f.COMMON, f.HOP, on_cue=True), 0)
        error = f.fit(f.COMMON, f.BRIDGE, 8, f.HOP, -f.HALF)[1]/sqrt(13)
        self.assertAlmostEqual(error, 12.565, places=3)
        for loss in f.PROFILES:
            self.assertLess(f.fit(loss, f.BRIDGE, 8)[1]**2, 12*f.RMS**2)

    def test_full_search_and_timing_limits(self):
        for loss in f.PROFILES:
            candidates = f.survivors(loss)
            expected = f.PROFILES if loss == f.COMMON else (f.UNEQUAL,)
            self.assertEqual(candidates, {(p, f.STRING) for p in expected})
            for profile in expected:
                self.assertGreater(f.exclude_late_contact(loss, profile), 0)
            for strength, frame in ((7, -2400), (10, 2400), (8, -2400), (8, 1392)):
                lo, hi = f.fit(loss, f.STRING, strength, f.PROBE, frame)
                self.assertLess(hi**2, f.BUDGET2)
                actual = direct(loss, f.STRING, strength, frame, f.PROBE)
                self.assertLess(lo, actual)
                self.assertLess(actual, hi)

    def test_invalid_extrapolation(self):
        with self.assertRaises(ValueError):
            f.step(f.COMMON, f.STRING, 8, -1)
        with self.assertRaises(ValueError):
            f.step((1, 1, 1, 2), f.STRING, 8, 42)
        with self.assertRaises(ValueError):
            f.fit(f.UNEQUAL, f.STRING, 8, f.HALF)
        with self.assertRaises(ValueError):
            f.prior(f.COMMON, f.BRIDGE, 4, f.HOP, f.HALF+1)


if __name__ == "__main__":
    unittest.main()

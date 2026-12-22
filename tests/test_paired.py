# SPDX-License-Identifier: GPL-3.0-only
"""Timing on the moving bridge. Independent Runge-Kutta checks for Study 2e."""

from fractions import Fraction as Q
from math import pi, sqrt
import unittest

import paired as p
from bridge import B
from damped import HOP
from dominance import combine, dot, duals, norm
from render import bridge_starts
from transfer import samples


def integrate(loss, label, strength, initial, gradual):
    """Advance through the whole 20 ms in physical time with eight RK4 steps/frame."""
    model, site = p.SITES[label]
    spread, coupling = [pi*sqrt(x) for x in model]
    rates = [2*pi*440+d for d in (-spread, 0, spread, 0)]
    dt = 1/(8*p.RATE)
    total = 8*p.RISE

    def change(x, i):
        dx = [dt*880*pi*v for v in x[4:]]
        for j in range(4):
            other = x[3] if j < 3 else sum(x[:3])
            force = coupling*other-rates[j]*x[j]-float(loss[j])*x[j+4]
            if j == site:
                force -= float(strength)*(i/total if gradual else int(i > total/2))*x[j+4]
            dx.append(dt*force)
        return dx

    def shift(x, d, factor):
        return [a+factor*b for a, b in zip(x, d)]

    x = initial
    frames = []
    for i in range(total):
        if i%8 == 0:
            frames.append(x)
        # For a step all four stages belong on the same side of the switch.
        k1 = change(x, i if gradual else i+0.5)
        k2 = change(shift(x, k1, .5), i+.5)
        k3 = change(shift(x, k2, .5), i+.5)
        k4 = change(shift(x, k3, 1), i+1 if gradual else i+.5)
        x = [v+(a+2*b+2*c+d)/6 for v, a, b, c, d in zip(x, k1, k2, k3, k4)]
    return frames, x


def transition(loss, label, gamma, frames):
    return [tuple(x/p.FIXED for x in row) for row in p.step(loss, label, gamma, frames)]


def advance(state, matrix):
    return [dot(row, state) for row in matrix]


class Paired(unittest.TestCase):
    def test_rise_and_step_at_the_bridge_and_at_the_string(self):
        for index, loss in enumerate(p.PROFILES):
            start = index*(p.LENGTH+p.RATE//5)
            before = p.RATE-p.RISE//2
            state = bridge_starts()[B]
            for _ in range(5):
                state = advance(state, transition(loss, p.STRING, 0, Q(before, 5)))
            first, last = [integrate(loss, p.STRING, 8, state, g)[0] for g in (False, True)]
            for readings, name in ((first, "02-fading.wav"), (last, "02-press.wav")):
                recorded = samples(name, range(start+before, start+before+p.RISE))
                self.assertLess(max(abs(x[-1]-y) for x, y in zip(readings, recorded)), .501)
            delta = [abs(x-y) for x, y in zip(first[240], last[240])]
            self.assertTrue(25 < delta[5] < 25.3)
            self.assertLess(delta[7], .02)
            frames = range(start, start+p.LENGTH)
            step, rise = [samples("02-"+name+".wav", frames) for name in ("fading", "press")]
            self.assertEqual(max(abs(a-b) for a, b in zip(step, rise)), 1)

    def test_rewind_interpolation_and_forward_fit(self):
        for label, loss, gamma in ((p.BRIDGE, p.PROFILES[0], Q(43, 8)),
                                   (p.STRING, p.PROFILES[1], Q(471, 50))):
            interpolated = p.rewind(loss, label, gamma)
            direct = p.correction(loss, label, gamma)
            self.assertLess(max(abs(x-y) for r, s in zip(interpolated, direct)
                                for x, y in zip(r, s)), 10**18)
            x = [.2, .7, -.4, .3, -.1, .6, .3, .1]
            _, out = integrate(loss, label, gamma, x, True)
            recovered = advance(out, [[v/p.FIXED for v in row] for row in p.ramp(loss, label, gamma)])
            self.assertLess(norm([a-b for a, b in zip(x, recovered)]), 5e-8)

    def test_refit_at_start_of_rise(self):
        # Propagate forwards from 1064 ms, independently of the rewind calculation.
        loss, label, gamma = p.PROFILES[1], p.STRING, Q(471, 50)
        start = 64*24
        hop = transition(loss, label, gamma, HOP)
        first = transition(loss, label, gamma, HOP-start-p.RISE)
        cols = []
        for j in range(8):
            x = [int(i == j) for i in range(8)]
            _, out = integrate(loss, label, gamma, x, True)
            col = []
            for k in range(12):
                out = advance(out, first if k == 0 else hop)
                col.append(out[-1])
            for probe in p.PAIR:
                back = transition(loss, label, 0, -Q(probe+start, 2))
                col.append(advance(advance(x, back), back)[-1])
            cols.append(col)
        for source_rise in (False, True):
            y = p.readings(loss, gradual=source_rise)
            pred = combine(cols, [dot(row, y) for row in duals(cols)])
            err = norm([a-b for a, b in zip(y, pred)])
            lo, hi = p.fit(loss, p.PAIR, 1074, gamma, True, gradual=source_rise)
            self.assertLess(lo, err)
            self.assertLess(err, hi)

    def test_windows_and_both_laws(self):
        for i, loss in enumerate(p.PROFILES):
            tail, counts = p.certify(loss)
            self.assertGreater(tail, 0)
            self.assertEqual(set(counts), {p.PAIR, p.KEEP})
            for probes, limit in p.LIMITS.items():
                first, last, (lo, hi) = limit[i]
                self.assertTrue(lo < first[0] < last[0] < hi)
                self.assertGreater(counts[probes], 0)
            for probes, points in p.CONTROLS.items():
                self.assertEqual([ms for ms, g in points], [900, 1100])
                for point in points:
                    err = p.witness(loss, probes, *point)
                    self.assertLess(float(err)/sqrt(14), 3.6 if probes == p.SHIFT else 21)

    def test_quarter_cycle_with_the_original_error_allowances(self):
        for source in p.PROFILES:
            for ms in (900, 1100):
                old, extra = p.shifted_quarter(source, ms)
                self.assertLess(old, Q(247, 10))
                self.assertLess(extra, Q(1, 10))

    def test_guards(self):
        loss = p.PROFILES[0]
        with self.assertRaises(ValueError):
            p.fit(loss, (2600, 2800), 1000, 8, True)
        with self.assertRaises(ValueError):
            p.cover(loss, loss, p.STRING, [(890, 1000)])
        with self.assertRaisesRegex(ValueError, "unresolved"):
            p.cover(loss, loss, p.STRING, [(1000, 1000)])


if __name__ == "__main__":
    unittest.main()

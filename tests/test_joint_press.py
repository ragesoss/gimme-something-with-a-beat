# SPDX-License-Identifier: GPL-3.0-only
"""Timing and shape in Study 3g. Check the bounds against physical carriers."""

from math import cos, sin, sqrt, tau
import unittest

import joint_press as p
from dominance import combine, dot, duals, norm
from transfer import samples


def physical(frame, rise, midpoint):
    t = frame/24000
    dt = t-midpoint/1000
    loss = max(0, dt)
    if rise:
        # Area under a clipped ramp from the difference of two hinges.
        loss = (max(0, dt+.010)**2-max(0, dt-.010)**2)/.040
    x = []
    for j, rate in enumerate((.92, .98, .96, .99)):
        scale = rate**(48*t)*((2/3)**(48*loss) if j%2 == 0 else 1)
        angle = tau*440*(j//2+1)*t
        x.extend((scale*cos(angle), scale*sin(angle)))
    return tuple(x)


def exact_time(t, rise, y):
    x = [physical(i, rise, t) for i in p.OLD]
    inv = duals(tuple(zip(*x)))
    c = [dot(v, y) for v in inv]
    r = norm([dot(row, c)-v for row, v in zip(x, y)])
    return c, inv, sqrt(175**2-r*r)


class JointPress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = list(p.cover())
        cls.y = p.readings(2)

    def test_design_from_old_counts(self):
        self.assertEqual(p.anchor(), (975, 23395))
        self.assertEqual(len(set(p.FRAMES)), 26)
        self.assertTrue(set(p.FRAMES).isdisjoint(p.OLD))
        self.assertEqual(p.EXAMPLE, (23122, 23395, 23613))
        self.assertEqual(len(p.PAIRS), 60)
        self.assertEqual(p.LONG, 17)
        for j, i in enumerate(p.FRAMES, -13):
            self.assertLess(abs((i-23395)*11-600*j), 6)

    def test_two_sounds_and_their_difference(self):
        step, rise = (p.report(r, range(p.LENGTH)) for r in (False, True))
        self.assertEqual(step, samples("03-contact.wav", range(40800, 40800+p.LENGTH)))
        self.assertEqual(tuple(step[i] for i in p.OLD), self.y)
        self.assertEqual(tuple(rise[i] for i in p.OLD), self.y)
        self.assertEqual(max(abs(x-y) for x, y in zip(step, rise)), 46)
        self.assertEqual(step[:23160], rise[:23160])
        self.assertEqual(step[23640:], rise[23640:])
        difference = samples("03-press.wav", range(81600, 81600+p.LENGTH))
        self.assertEqual(max(map(abs, difference)), 9246)
        self.assertTrue(all(i == 0 for i in difference[:23160]+difference[23640:]))

    def test_example_and_controls(self):
        cases = ((p.EXAMPLE, 10, (973.56, 976.50), (963.26, 966.62)),
                 (p.FRAMES, 10, (973.78, 976.18), (963.26, 966.62)),
                 (p.FRAMES, 7, (974.12, 975.88), (963.66, 966.22)))
        for frames, noise, step, rise in cases:
            for r, bounds in enumerate((step, rise)):
                y = dict(zip(frames, p.report(r, frames)))
                sel = p.retain(self.cells, y, noise)
                self.assertEqual({c.rise for c in sel}, {bool(r)})
                self.assertEqual(p.extent(sel, first=True), bounds)
        self.assertEqual(p.report(False, p.EXAMPLE), (2298, 2346, 2100))
        self.assertEqual(p.report(True, p.EXAMPLE), (2298, 2300, 2099))
        for i, j, t, rms, worst in p.pair_fits():
            values = dict(zip((i, j), p.report(True, (i, j))))
            sel = p.retain(self.cells, values, 10)
            self.assertLess(rms, 18.08)
            self.assertLess(worst, 5.3)
            self.assertTrue(any(lo <= t <= hi for lo, hi in p.spans(sel, False)))
            self.assertTrue(any(lo <= 975 <= hi for lo, hi in p.spans(sel, True)))

    def test_continuous_margins(self):
        self.assertEqual(p.extent(self.cells), (954.28, 991.54))
        self.assertGreater(p.timing_gap(self.cells, 2.7), 14.54)
        self.assertGreater(p.timing_gap(self.cells, 3.5), 20.33)
        gap, later = p.cross(self.cells)
        self.assertGreater(gap, 14.53)
        self.assertLessEqual(later, .86)

    def test_endpoints_and_off_grid_times(self):
        # Check all the two-row support ranges at selected individual times,
        # using the full 49-dimensional vectors, without a cell enlargement.
        for r in (False, True):
            for t in (955, 961.021, 970.813, 971.565, 972.126, 975, 980.371, 991):
                c, inv, radius = exact_time(t, r, self.y)
                z = [physical(i, r, t) for i in p.FRAMES]
                for cell in (a for a in self.cells if a.rise == r and a.tick <= 50*t <= a.tick+1):
                    for (i, j), (lo, hi) in zip(p.PAIRS, cell.intervals):
                        v = [(b-a)/2 for a, b in zip(z[i], z[j])]
                        m, d = dot(v, c), radius*norm(combine(inv, v))
                        self.assertLess(lo, m-d)
                        self.assertGreater(hi, m+d)
                values = {i: dot(a, c)+7*(-1)**k for k, (i, a) in enumerate(zip(p.FRAMES, z))}
                sel = p.retain(self.cells, values, 7)
                self.assertTrue(any(lo <= t <= hi for lo, hi in p.spans(sel, r)))
                self.assertEqual({a.rise for a in sel}, {r})
                lo, hi = p.extent(sel)
                self.assertLessEqual(hi-lo, 2.700001)

    def test_ambiguous_whole_note(self):
        errors, gap = p.rivals()
        self.assertLess(max(errors), 24.976)
        self.assertLess(gap, 19.873)
        x, y = [[dot(physical(i, r, 978), c) for i in range(p.LENGTH)]
                for r, c in enumerate(p.RIVALS)]
        self.assertAlmostEqual(max(abs(a-b) for a, b in zip(x, y)), gap, places=7)
        for wave, error in zip((x, y), errors):
            self.assertAlmostEqual(norm([wave[i]-v for i, v in zip(p.OLD, self.y)])/7,
                                   error, places=7)
        both = {i: (x[i]+y[i])/2 for i in p.FRAMES}
        sel = p.retain(self.cells, both, 10)
        for r in (False, True):
            self.assertTrue(any(lo <= 978 <= hi for lo, hi in p.spans(sel, r)))

    def test_invalid_data(self):
        for values, error in (({123: 1}, 7), ({p.FRAMES[0]: float('nan')}, 7), ({}, -1)):
            with self.assertRaises(ValueError):
                p.retain(self.cells, values, error)
        with self.assertRaises(ValueError):
            p.extent([])
        with self.assertRaises(ValueError):
            p.timing_gap(self.cells, 0)


if __name__ == "__main__":
    unittest.main()

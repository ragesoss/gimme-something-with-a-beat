# SPDX-License-Identifier: GPL-3.0-only
"""Independent time-domain checks and continuous duration tests for Study 3h."""

from math import cos, sin, sqrt, tau
import unittest

import joint_press as j
import press_duration as p
from dominance import combine, dot, duals, norm
from duration_fits import FITS, RIVALS, WHOLE


def physical(frame, midpoint, width):
    """Integrate the clipped rate as a difference of squared hinges."""
    t = frame/24000
    u = t-midpoint/1000
    d = width/1000
    area = max(u, 0)
    if width:
        area = (max(0, u+d/2)**2-max(0, u-d/2)**2)/(2*d)
    row = []
    for i, r in enumerate((.92, .98, .96, .99)):
        scale = r**(48*t)*((2/3)**(48*area) if i%2 == 0 else 1)
        angle = tau*t*(440 if i < 2 else 880)
        row.extend((scale*cos(angle), scale*sin(angle)))
    return tuple(row)


def predictions(frames, midpoint, width, c):
    return [dot(physical(i, midpoint, width), c) for i in frames]


class Duration(unittest.TestCase):
    def test_model_and_recording(self):
        for w in p.CLIPS:
            self.assertEqual(p.report(w, p.OLD), p.readings(2))
        for w in (0, 20):
            self.assertEqual(p.report(w, range(p.LENGTH)), j.report(bool(w), range(p.LENGTH)))
        self.assertEqual(p.report(10, (23122, 23395, 23613)), (2298, 2324, 2100))
        self.assertGreater(p.check_signs(), 902)
        self.assertEqual(len(p.FRAMES), 26)
        # Difference samples start 5.1 and 5.5 seconds into the file.
        c = [v for a, phi in zip((8000, 2800, 6000, 2100), (0, .3, 1.3, -.2))
             for v in (a*cos(phi), -a*sin(phi))]
        for start, a, b in ((122400, 0, 10), (132000, 10, 20)):
            heard = p.samples("03-duration.wav", range(start, start+4800))
            x, y = (predictions(range(21000, 25800), 975, w, c) for w in (a, b))
            self.assertTrue(all(abs(v-400*(s-t)) < .501 for v, s, t in zip(heard, x, y)))

    def test_continuous_exclusions_and_witnesses(self):
        cases = {
            (0, 7): ((0, 6.5), (0, 6.6)), (0, 1): ((0, 1.5), (0, 1.6)),
            (10, 7): ((4.1, 15.9), (4, 16)), (10, 1): ((9.2, 10.7), (9.1, 10.8)),
            (20, 7): ((13.5, 20), (13.4, 20)), (20, 1): ((19.1, 20), (19, 20)),
        }
        self.assertEqual(cases.keys(), FITS.keys())
        for key, spans in cases.items():
            self.assertEqual(p.ranges(*key), spans)
            self.assertGreater(p.check_clip(*key), 0)
            clip, noise = key
            for lo, hi, t, c in FITS[key]:
                for w in (lo, (lo+hi)/2, hi):
                    old = predictions(p.OLD, t, w, c)
                    new = predictions(p.FRAMES, t, w, c)
                    self.assertLess(norm([a-b for a, b in zip(old, p.readings(2))]), 175)
                    self.assertLess(max(abs(a-b) for a, b in zip(new, p.report(clip))), noise)

    def test_rectangles_against_fixed_parameter_support(self):
        # Retain all 49 coordinates of each dual. Test both signs of a
        # score near the step boundary and across the changing ramp.
        y = p.readings(2)
        for bounds in ((972, 977, 0, 5), (974.95, 975.05, 9.1, 9.2), (965, 966, 12, 20)):
            lower = p.box(*bounds, y)
            a, b, lo, hi = bounds
            for t in (a, b, a+.42*(b-a)):
                for w in (lo, hi, lo+.39*(hi-lo)):
                    rows = [physical(i, t, w) for i in p.OLD]
                    inv = duals(tuple(zip(*rows)))
                    c = [dot(z, y) for z in inv]
                    rho = sqrt(175**2-sum((v-dot(z, c))**2 for z, v in zip(rows, y)))
                    for raw, _, _ in p.RULES[::4]:
                        for sign in (-1, 1):
                            weights = p.normalise({i: sign*v for i, v in raw.items()})
                            v = combine([physical(p.FRAMES[i], t, w) for i, _ in weights],
                                        [u for _, u in weights])
                            self.assertLess(lower(weights), dot(v, c)-rho*norm(combine(inv, v)))

    def test_near_optimal_reader(self):
        parts = list(p.bands())
        self.assertEqual(len(parts), 2)
        self.assertTrue(all(x > 0 for pair in parts for x in pair))
        for (clip, _), fits in FITS.items():
            for lo, hi, t, c in fits:
                for w in (lo, hi):
                    v = predictions(p.FRAMES, t, w, c)
                    for noise in ([-7]*26, [7]*26, [7, -7]*13, [0]*26):
                        guess = p.estimate([x+e for x, e in zip(v, noise)])
                        self.assertLessEqual(abs(w-guess), 8.5)

    def test_identical_reports(self):
        for frames, rivals, limit in ((p.FRAMES, RIVALS, 6.999), (range(p.LENGTH), WHOLE, 6.962)):
            z = p.common_report(frames, rivals)
            for data in rivals:
                old = predictions(p.OLD, *data)
                self.assertLess(norm([a-b for a, b in zip(old, p.readings(2))])/7, 24.995)
                new = predictions(frames, *data)
                self.assertLess(max(abs(a-b) for a, b in zip(z, new)), limit)
        self.assertEqual(RIVALS[1][1]-RIVALS[0][1], 16.96)
        self.assertEqual(WHOLE[1][1]-WHOLE[0][1], 15)
        self.assertEqual(p.estimate(p.common_report()), 8.5)

    def test_noiseless_blind_interval(self):
        a, b = 23395, 23450
        self.assertFalse(any(a < i < b for i in (*p.OLD, *p.FRAMES)))
        t = (a+b)/48
        c = [v for level, phi in zip((8000, 2800, 6000, 2100), (0, .3, 1.3, -.2))
             for v in (level*cos(phi), -level*sin(phi))]
        for w in (0, .01, 1, 55/24):
            old = predictions(p.OLD, t, w, c)
            self.assertLess(norm([v-y for v, y in zip(old, p.readings(2))])/7, 1.363)
            for i in (*p.OLD, *p.FRAMES):
                self.assertAlmostEqual(p.gain(i, t, w), p.gain(i, t, 0), places=12)

    def test_guards(self):
        for v in ([], [0]*25, [0]*25+[float('nan')]):
            with self.assertRaises(ValueError):
                p.estimate(v)
        with self.assertRaises(ValueError):
            p.normalise({26: 1})
        with self.assertRaises(ValueError):
            p.verify(0, 5, [])


if __name__ == "__main__":
    unittest.main()

# SPDX-License-Identifier: GPL-3.0-only
"""Continuous and direct time-domain checks for Study 3i."""

from itertools import product
from math import cos, sin, tau
import unittest

import adaptive_press as p
from dominance import combine, dot, norm
from duration_fits import WHOLE
from phase import PHASES, coefficients
from press_duration import common_report, predict, report


def sample(i, t, w, c):
    """Integrate the clipped change of rate with two squared hinges."""
    u = i/24-t
    area = max(u, 0)
    if w:
        area = (max(0, u+w/2)**2-max(0, u-w/2)**2)/(2*w)
    total = 0
    for j, rate in enumerate((.92, .98, .96, .99)):
        k = tau*(440 if j < 2 else 880)*i/24000
        scale = rate**(i/500)
        if j in (0, 2):
            scale *= (2/3)**(.048*area)
        total += scale*(cos(k)*c[2*j]+sin(k)*c[2*j+1])
    return total


class Adaptive(unittest.TestCase):
    def test_six_branches(self):
        self.assertEqual(len(p.STARTS), len(p.CUTS)+1)
        for j, cut in enumerate(p.CUTS):
            self.assertEqual(p.choose(0, cut-.01), p.frames(j))
            self.assertEqual(p.choose(0, cut), p.frames(j+1))
        for j in range(len(p.STARTS)):
            frames = set(p.frames(j))
            self.assertEqual(len(frames), 26)
            self.assertTrue(set(p.PILOT) <= frames)
            self.assertFalse(frames & set(p.OLD))
        for w, answer in zip((0, 10, 20), (8, 9.8, 12)):
            self.assertEqual(report(w, p.PILOT), (2478, 2000))
            frames = p.choose(2478, 2000)
            self.assertEqual(frames, p.frames(3))
            data = dict(zip(frames, report(w, frames)))
            taken = []

            def read(i):
                taken.append(i)
                return data[i]

            self.assertEqual(p.twenty_six(read), answer)
            self.assertEqual(tuple(taken[:2]), p.PILOT)
            self.assertEqual(len(taken), 26)
            self.assertEqual(set(taken), set(frames))
        with self.assertRaises(ValueError):
            p.choose(float('nan'), 0)
        with self.assertRaises(ValueError):
            p.estimate(dict.fromkeys(p.frames(3), float('inf')))

    def test_noisy_coverage(self):
        for test in p.TESTS:
            parts = list(p.check(test))
            self.assertEqual(len(parts), 7)
            self.assertTrue(all(n > 0 for n in parts))
        # The earlier full-note rivals can still follow the same branch.
        chosen = p.choose(*common_report(p.PILOT, WHOLE))
        data = dict(zip(chosen, common_report(chosen, WHOLE)))
        for t, w, c in WHOLE:
            self.assertLess(max(abs(sample(i, t, w, c)-data[i]) for i in chosen), 7)
            self.assertLessEqual(abs(p.estimate(data)-w), 8)

    def test_readings_near_the_cuts(self):
        seen = set()
        for t in range(958, 990):
            for w in (0, 1.8, 4, 9, 16, 17.8, 20):
                c = coefficients(PHASES)
                values = {i: sample(i, t, w, c) for i in (*p.COMMON, *p.NEAR)}
                for a, b in product((-7, 7), repeat=2):
                    z = {i: v+(a if i % 2 else b) for i, v in values.items()}
                    for i, e in zip(p.PILOT, (a, b)):
                        z[i] = values[i]+e
                    seen.add(p.branch(*(z[i] for i in p.PILOT)))
                    self.assertLessEqual(abs(p.estimate(z)-w), 8)
        self.assertEqual(seen, set(range(6)))

    def test_disjoint_windows(self):
        y = p.readings(2)
        for n, width in ((27, 34/24), (432, 3/24)):
            occupied = set()
            for frames, t, w, c in p.fixed_rivals(n):
                self.assertEqual(w, width)
                self.assertFalse(occupied.intersection(frames))
                occupied.update(frames)
                self.assertAlmostEqual((t-w/2)*24, frames.start-1)
                self.assertAlmostEqual((t+w/2)*24, frames.stop)
                for d in (0, w):
                    errors = [sample(i, t, d, c)-v for i, v in zip(p.OLD, y)]
                    self.assertLess(norm(errors)/7, 24.15)
            self.assertEqual(len(occupied), n*(round(width*24)-1))

    def test_unseen_zero(self):
        t, c = p.hidden()
        self.assertLess(norm([sample(i, t, 0, c)-y for i, y in zip(p.OLD, p.readings(2))]), 48)
        self.assertAlmostEqual(dot(p.string_a(23442), c), 0)
        self.assertLess(max(abs(a-b) for a, b in zip(predict(range(36000), t, 0, c),
                                                   predict(range(36000), t, 2/24, c))), 1e-9)
        for w in (0, 2/24):
            _, _, (a, b) = p.ten(lambda i: sample(i, t, w, c), exact=True)
            self.assertAlmostEqual((a+b)/2, 1/24)

    def test_uniform_error_bounds(self):
        self.assertTrue(all(p.check_window()))
        a, b = p.check_precision()
        self.assertLess(a, p.TIME_ERROR)
        self.assertLess(b, p.LOSS_ERROR)
        self.assertGreater(p.gain(p.LATE, p.START, 0), .392)
        self.assertGreater(p.gain(3, -p.TIME_ERROR, 20), .94)
        for h, k in ((3/24, 2), (5/24, 1)):
            self.assertGreater((1.30-2*(h-p.TIME_ERROR))**2/(8*1.30)-k*p.TIME_ERROR,
                               2*p.LOSS_ERROR)
        _, _, inv = p.fit([p.free(i) for i in p.EARLY], [0.]*8)
        for j, i in enumerate(p.EARLY):
            for k, x in enumerate(combine(inv, p.free(i))):
                self.assertAlmostEqual(x, float(j == k))

    def test_ten_adaptive_readings(self):
        c = coefficients(PHASES)
        for t in (961.15, 970.4, 975, 975.9375, 976.75, 986.811):
            for w in (0, .01, 1/12, .25, 1, 2.5, 10, 20):
                def read(i):
                    taken.append(i)
                    return sample(i, t, w, c)

                taken = []
                mid, last, (a, b) = p.ten(read, exact=True)
                self.assertEqual(taken, [*p.EARLY, p.LATE, last])
                self.assertAlmostEqual(mid, t)
                self.assertLessEqual(abs((a+b)/2-w), 1/24+1e-8)
                if w > 2/24:
                    self.assertAlmostEqual(a, w)
                    self.assertAlmostEqual(b, w)
                for signs in ((1,)*10, (-1,)*10, (1, -1)*5, (-1, 1)*5):
                    taken = []
                    noise = iter(signs)
                    mid, last, (a, b) = p.ten(lambda i: read(i)+next(noise)/16)
                    self.assertEqual(taken, [*p.EARLY, p.LATE, last])
                    self.assertLess(abs(mid-t), .032)
                    self.assertLessEqual(a, w)
                    self.assertGreaterEqual(b, w)
                    self.assertLess(b-a, 1.30)
                    self.assertTrue(-5/24-1e-10 <= last/24-mid <= 3/24+1e-10)


if __name__ == "__main__":
    unittest.main()

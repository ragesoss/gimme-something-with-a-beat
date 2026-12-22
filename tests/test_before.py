# SPDX-License-Identifier: GPL-3.0-only
"""Check the prospective sampling experiment and its adversarial replies."""

from fractions import Fraction as Q
from math import comb, sqrt
import unittest

import before as b
from paired import ramp
from transfer import dot, samples


def direct(index, spread, gamma, mid, hit, rise):
    """Propagate a single strike forwards, without any precombined weights."""
    def move(h, strength, dt):
        return [dot(row, h)/b.FIXED for row in b.flow(index, spread, strength, dt)]

    label, loss = b.MODES[index]
    x = [0]*4+list(hit)+[0]
    early = [move(x, 0, frame)[-1] for frame in b.PAIR]
    x = move(x, 0, mid-b.HALF*rise)
    if rise:
        _, x = ramp(loss, label, gamma, play=x, spread=spread)
    values = []
    last = mid+b.HALF*rise
    for frame in b.FRAMES[:12]:
        x = move(x, gamma, frame-last)
        values.append(x[-1])
        last = frame
    return values+early


class Prospective(unittest.TestCase):
    def test_bernstein_maps(self):
        for n, convert, scale in ((2, b.quadratic, 2), (3, b.cubic, 6)):
            for power in range(n+1):
                rows = [(Q(j, n)**power,) for j in range(n+1)]
                controls = convert(*rows)
                for u in (Q(0), Q(1, 17), Q(2, 3), Q(1)):
                    predicted = sum(c*comb(n, i)*u**i*(1-u)**(n-i)
                                    for i, (c,) in enumerate(controls))
                    self.assertEqual(predicted, scale*u**power)

    def test_whole_family(self):
        margins = b.certify()
        self.assertEqual(len(margins), 8)
        self.assertGreater(min(x[0] for x in margins.values()), 1340)
        self.assertGreater(min(x[1] for x in margins.values()), 255)
        self.assertGreater(min(x[2] for x in margins.values()), Q(9457, 100))

    def test_scores_and_clock(self):
        # Check signs, time direction, the three hammer columns and both laws.
        hit = (11200, 17450, 12300)
        for index in range(4):
            offset, gamma = b.OFFSETS[index], b.STRENGTHS[index%3]
            origin = b.ORIGINS[index%2]
            series = b.series(index, offset, gamma, origin)
            for n, rise in ((31, False), (373, True)):
                values = direct(index, offset, gamma, origin+2*n, hit, rise)
                for j, w in enumerate(b.scores(index)):
                    pos = 9*rise+3*j
                    expected = dot(w, values)/b.UNIT
                    actual = dot(series[n][pos:pos+3], hit)/(b.UNIT*b.FIXED)
                    self.assertAlmostEqual(expected, actual, places=7)
                guess = b.estimate([round(x) for x in values])
                self.assertLessEqual(abs(guess-Q(origin+2*n, 24)), 82)

    def test_interior_and_noise(self):
        for i, ms in enumerate((Q(3641, 4), Q(3739, 4), Q(4261, 4), Q(4397, 4))):
            v = direct(i, Q(-7, 2000), Q(803, 100), 24*ms, (18000, 10000, 18000), i%2 == 1)
            w = b.TIME[i]
            for sign in (-1, 1):
                counts = [round(x+sign*91*z/b.UNIT) for x, z in zip(v, w)]
                self.assertLess(sum((x-y)**2 for x, y in zip(v, counts)), 14*25**2)
                self.assertLessEqual(abs(b.estimate(counts)-ms), 82)
        with self.assertRaises(ValueError):
            b.estimate([0]*13)

    def test_any_choice_and_the_old_pair(self):
        for pair, n, limit in ((b.UNCALIBRATED, 2, 22.69), (b.SINGLE, 1, 24.87),
                               (b.DOUBLE, 2, 24.974)):
            self.assertLess(max(b.collision(pair, n)), limit)
            for ms, gamma, spread, hit, rise in pair:
                if pair != b.UNCALIBRATED:
                    self.assertTrue(Q(79, 10) <= gamma <= Q(81, 10))
        self.assertLess(max(b.old_pair()), 24.855)
        self.assertEqual(b.shared_counts(), b.REPLY+(7884, 127))
        self.assertEqual(b.estimate(b.shared_counts()), 1018)

    def test_recording_and_difference(self):
        counts = b.shared_counts()
        raw = []
        for i, case in enumerate(b.DOUBLE):
            v = [x/b.FIXED for x in b.predictions(case, b.PAIR)]
            raw.append(v)
            rms = sqrt(sum((x-y)**2 for x, y in zip(v, counts))/14)
            self.assertAlmostEqual(rms, (24.72528, 24.96271)[i], places=4)
        raw.append([90*(x-y) for x, y in zip(*raw)])
        for i, part in enumerate(raw):
            y = samples("02-before.wav", [k+i*64800 for k in b.FRAMES])
            self.assertLess(max(abs(x-z) for x, z in zip(part, y)), .501)


if __name__ == "__main__":
    unittest.main()

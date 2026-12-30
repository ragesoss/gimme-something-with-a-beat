# SPDX-License-Identifier: GPL-3.0-only
"""Study 3p. Compare the integer bounds with the original sample model."""
from fractions import Fraction
from math import cos, dist, sin, sqrt, tau
import unittest

import bend as b
import ringing as r


class Bend(unittest.TestCase):
    def test_sample_model(self):
        b.check_constants()
        self.assertEqual(tuple(round(t*r.RATE) for t in r.times(r.EXAMPLE)), b.FRAMES)
        notes = [r.Note(p, 30, 210) for p in r.SLOPES]
        a, d, *upper = r.columns(r.EXAMPLE, notes=notes)
        for row, original in zip(b.data(), zip(a, d, r.observations()), strict=True):
            self.assertLess(dist([v/b.S for v in row], original), 1e-12)
        for h, c, s in zip(notes, upper[::2], upper[1::2]):
            self.assertEqual((c[0], s[0]), (0, 0))
            for row, original in zip(b.upper(h.slope), zip(c[1:], s[1:]), strict=True):
                self.assertLess(dist([v/b.S for v in row], original), 1e-12)

    def test_integral(self):
        # Simpson's rule integrates each cubic exactly, even partway through.
        offsets = [-3.75, .50, -4.25, -.25, 4.25, 4.25, 4.25]
        total = 0
        for j, (a, d) in enumerate(zip(offsets, offsets[1:])):
            def hz(i):
                u = Fraction(i, 720)
                return Fraction(a)+Fraction(d-a)*u*u*(3-2*u)
            for n in (0, 1, 111, 327, 719, 720):
                area = n*(hz(0)+4*hz(Fraction(n, 2))+hz(n))/(6*b.RATE)
                self.assertEqual(b.smooth_phase(720*(j+1)+n), (total+area)*b.T//1)
            total += area

    def test_waveform(self):
        record = b.paths()['witness']
        steps = b.expand(record)
        self.assertEqual((len(steps), max(b.STEPS)), (2878, 1441))
        self.assertEqual(sum(a != d for a, d in zip(steps, steps[1:])), 307)
        self.assertLessEqual(max(map(abs, steps)), b.PARTS)
        # Rotate the original columns while walking the actual sample times.
        a, d, c, s = r.columns(r.EXAMPLE, notes=(r.Note(0, 30, 210),))
        times = r.times(r.EXAMPLE)
        angle, sound = 0., []
        for i, t in enumerate(times):
            if i >= 2:
                angle += tau*4.061*steps[i-2]/b.PARTS*(t-times[i-1])
            x, y = c[i]*cos(angle)-s[i]*sin(angle), s[i]*cos(angle)+c[i]*sin(angle)
            sound.append(sum(w*z for w, z in zip(record['old']+record['upper'], (a[i], d[i], x, y))))
        err = dist(sound, r.observations())/sqrt(len(sound))
        bound = sqrt(b.witness(record)/b.N)/b.D
        self.assertAlmostEqual(err, .1099999076086, places=12)
        self.assertAlmostEqual(bound, err, places=11)
        self.assertLess(bound, .109999907609)
        self.assertLess(sqrt(b.smooth()/b.N)/b.D, .109712573615)
        self.assertLess(sqrt(b.held()/b.N)/b.D, .104211915185)

    def test_all_rivals_and_player(self):
        b.reject_short()
        silent = [j for j, t in enumerate(r.times(r.EXAMPLE)) if t <= .060 or t >= .180]
        old, other = r.columns(r.EXAMPLE, notes=())
        a, d, y = [[row[j] for j in silent] for row in (old, other, r.observations())]
        gram = [[r.dot(x, z) for x in (a, d)] for z in (a, d)]
        u, v = r.solve(gram, 0, r.dot(a, y), r.dot(d, y))
        self.assertAlmostEqual(dist(y, [u*x+v*z for x, z in zip(a, d)])/sqrt(b.N),
                               .14726879303, places=10)
        checks = b.paths()
        count, depth = b.cover(b.long_forms(checks, b.LOW))
        self.assertGreater(count, 0)
        self.assertLessEqual(depth, 22)
        forms = b.long_forms(checks, b.HIGH)
        record = checks['witness']
        self.assertLess(b.witness(record), b.BUDGET*b.D)
        for centre in (29, 5096):
            for i in range(centre-9, centre+10):
                with self.subTest(frame=i):
                    if i == centre:
                        self.assertLess(b.witness(record, (i,)), b.BUDGET*b.D)
                    else:
                        b.cover(b.add_sample(forms, i))

    def test_reject_bad_certificates(self):
        for steps in ([], [0], [len(b.STEPS)+1], [[len(b.STEPS), b.PARTS+1]]):
            with self.assertRaises(ValueError):
                b.expand({'steps': steps})
        with self.assertRaises(ValueError):
            b.outside((1500,))
        with self.assertRaises(ValueError):
            b.edge_cos(b.RATE, 500)
        zero = [[0]*3 for _ in range(3)]
        self.assertFalse(b.positive(zero))
        with self.assertRaises(ArithmeticError):
            b.cover([zero], max_depth=3)


if __name__ == '__main__':
    unittest.main()

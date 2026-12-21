# SPDX-License-Identifier: GPL-3.0-only
"""Finite observations, sharp pairs and a timed hammer on the moving bridge."""

import cmath
from math import asin, copysign, cos, sin, sqrt, tau
import unittest

import bridge
import fresh as f


class SharpBoundTests(unittest.TestCase):
    def test_equal_raw_readings_at_the_threshold(self):
        # Exercise both sides of each transition, including exact data.
        for s in (0, 0.01, f.spread(), 0.5, 0.707, sqrt(0.5), 0.95, 1):
            for budget in (0, 0.3, 1):
                edge = max(0, budget*s*(1-2*s*s))
                for noise in (0, f.EPS, edge/2, edge, 2*edge, 0.7):
                    with self.subTest(s=s, budget=budget, noise=noise):
                        w, error = f.optimal_four(s, budget, noise)
                        terms, errors = f.witness(s, budget, noise)
                        self.assertAlmostEqual(sum(w), 1)
                        self.assertLessEqual(sum(abs(b) for _, b in terms), budget+1e-14)
                        self.assertLessEqual(max(abs(u) for u, _ in terms), s)
                        self.assertLessEqual(max(map(abs, errors)), noise+1e-14)
                        pairs = []
                        for k, e in zip((1, 3), errors):
                            pair = []
                            for sign in (-1, 1):
                                t = sign*k*f.T
                                signal = sum(b*sin((tau*f.F+asin(u)/f.T)*t)
                                             for u, b in terms)
                                a = signal + sign*e
                                # Negate the nuisance. Subtract E throughout
                                # and add a new cosine of height 2E at zero.
                                b = -signal - sign*e + sign*error*cos(tau*f.F*t)
                                self.assertAlmostEqual(a, b, places=11)
                                pair.append(a)
                            pairs.append(pair)
                        self.assertAlmostEqual(f.contrast(pairs, w), error, places=11)

    def test_all_three_weight_rules(self):
        for s in (0, 0.1, 0.5, 0.7, sqrt(0.5), 0.8, 1):
            for noise in (0, 0.01, 0.4):
                w, bound = f.optimal_four(s, noise=noise)
                for j in range(501):
                    x = asin(s)*j/500
                    leakage = abs(w[0]*sin(x)+w[1]*sin(3*x))
                    self.assertLessEqual(2*(leakage+noise*sum(map(abs, w))), bound+1e-13)
                    if w[1] < 0:
                        gain = w[0]*cos(x)+w[1]*cos(3*x)
                        self.assertGreaterEqual(gain, 1-1e-13)

    def test_one_span_or_four_intervals_on_the_same_data(self):
        s, p = f.spread(), f.spread(f.INNER_BAND)
        self.assertLess(sqrt(s*s-s*p+p*p), f.spread(0.82))
        for fr in f.FREQUENCIES:
            d = abs(fr-f.F)
            self.assertTrue(0.21 <= d <= f.INNER_BAND or 0.82 <= d <= f.BAND)
        w, error = f.optimal_four(s, inner=p)
        self.assertAlmostEqual(error, 0.0021738364)
        self.assertLess(2*error/f.worst_kick(-286, w), 0.234)
        pairs = f.read_pairs(next(f.wav_parts()), f.HALF)
        centre = f.contrast(pairs, w)
        self.assertAlmostEqual(centre, 0.0024)
        self.assertGreater(centre, error)
        self.assertLess(centre, f.optimal_four(s, noise=0)[1])
        # Hit both endpoints for these particular samples, by adding a
        # central baseline and a fresh tone to the two signed witnesses.
        terms, errors = f.witness(s, inner=p)
        self.assertLessEqual(sum(abs(b) for _, b in terms), 1)
        self.assertLessEqual(max(map(abs, errors)), f.EPS)
        for sign in (-1, 1):
            amplitude = centre-sign*error
            for (left, right), k, e in zip(pairs, (1, 3), errors):
                old = sum(b*sin(k*asin(u)) for u, b in terms)
                self.assertAlmostEqual(sign*(old+e)+amplitude/2, right)
                self.assertAlmostEqual(-sign*(old+e)-amplitude/2, left)
        for j in range(1001):
            for d in (0.21+0.03*j/1000, 0.82+0.03*j/1000):
                x = tau*d*f.T
                response = abs(w[0]*sin(x)+w[1]*sin(3*x))
                self.assertLessEqual(2*(response+f.EPS*sum(map(abs, w))), error+1e-12)

    def test_examples_and_tighter_bands(self):
        for n, expected in enumerate((0.005252468, 0.000999063, 0.000474799)):
            s = f.spread(f.BAND/2**n)
            _, error = f.optimal_four(s)
            self.assertAlmostEqual(2*error, expected, places=9)
        self.assertEqual(f.spread(12), 1)
        self.assertEqual(f.optimal_four(0.5, noise=0.25), ((1, 0), 1.5))


class SpanTests(unittest.TestCase):
    def test_complex_identity_and_attained_real_error(self):
        for m in range(1, 7):
            for band, decay in ((f.BAND, 0), (f.BAND, 6), (0, 3), (12, 0)):
                w, error = f.powers(m, band=band, decay=decay)
                self.assertAlmostEqual(sum(w), 1)
                # At maximum spread, rotate the phase so the whole complex
                # contrast is real. Choose sample errors with matching signs.
                delta = asin(f.spread(band))/(tau*f.T)
                x = (tau*delta+1j*decay)*f.T
                response = sum(a*cmath.sin((2*j+1)*x) for j, a in enumerate(w))
                self.assertAlmostEqual(response, cmath.sin(x)**(2*m-1)*sum(map(abs, w)))
                rotation = cmath.exp(-1j*cmath.phase(2j*response))

                def read(t):
                    tone = cmath.exp((1j*tau*(f.F+delta)-decay)*t)
                    return (rotation*tone).real

                pairs = []
                for j, a in enumerate(w):
                    t = (2*j+1)*f.T
                    e = copysign(f.EPS, a)
                    pairs.append((read(-t)-e, read(t)+e))
                self.assertAlmostEqual(f.contrast(pairs, w), error, places=11)

    def test_when_the_next_pair_helps(self):
        with self.assertRaises(ValueError):
            f.powers(2, spacing=0.026)
        for decay, best in ((0, 4), (6, 5)):
            errors = [f.powers(m, decay=decay)[1] for m in range(1, 7)]
            self.assertEqual(errors.index(min(errors))+1, best)
        for band in (0.85, 3, 8, 10):
            s = f.spread(band)
            for m in range(1, 6):
                limit = s**(2*m-1)*(2*m-1-2*m*s*s)
                for noise in (1e-8, 0.0001, 0.5):
                    first = f.powers(m, band=band, noise=noise)[1]
                    second = f.powers(m+1, band=band, noise=noise)[1]
                    self.assertEqual(second < first, noise < limit)


class BridgeTimingTests(unittest.TestCase):
    def test_kick_mixture_from_real_samples(self):
        w, _ = f.optimal_four(f.spread())
        self.assertTrue(all(abs(fr-f.F) < f.BAND for fr in f.FREQUENCIES))
        for model in (bridge.A, bridge.B):
            h = (0.2, 0.3, 0.5)
            row = bridge.coefficients(model, h)
            self.assertAlmostEqual(sum(row), 0)
            for c in (-300, -286, 0, 255.6, 300):
                responses = f.unit_responses(c, model)
                mixed = sum(a*b for a, b in zip(responses, h))
                pairs = [(0, sum(a*cos(tau*fr*(c+k*f.HOP)/f.RATE)
                                 for a, fr in zip(row, bridge.pitches(model))))
                         for k in (1, 3)]
                self.assertAlmostEqual(f.contrast(pairs, w), mixed)
                self.assertGreaterEqual(abs(mixed), f.worst_kick(c)-1e-13)

    def test_best_placement_and_blind_spots(self):
        self.assertEqual(f.worst_kick(0), 0)
        self.assertEqual(f.best_centre(), -286)
        self.assertAlmostEqual(f.worst_kick(-286), 0.018519437)
        spots = f.blind_spots()
        self.assertEqual((spots[0], spots[-1]), (-300, 300))
        self.assertEqual(max(b-a for a, b in zip(spots, spots[1:])), 23)
        self.assertTrue(all(f.worst_kick(k) == 0 for k in spots))

    def test_two_placements_cover_continuous_lag(self):
        for c in f.CENTRES:
            self.assertEqual(f.timing_bound((c,))[0], 0)
        margin, loss = f.timing_bound()
        self.assertGreater(margin-loss, 0.0075)
        self.assertLess(loss, 0.000053)
        self.assertLess(2*f.optimal_four(f.spread())[1], 0.701*(margin-loss))
        # Check halfway between subdivision endpoints as well.
        for i in range(-8*f.LAG, 8*f.LAG):
            better = max(f.worst_kick(c-(i+0.5)/8) for c in f.CENTRES)
            self.assertGreaterEqual(better, margin-loss)
        with self.assertRaises(ValueError):
            f.timing_bound((-286,))

    def test_four_clips_as_distributed(self):
        a, b, old, struck = f.wav_parts()
        self.assertNotEqual(a, b)
        self.assertEqual(old[:f.HALF], struck[:f.HALF])
        for k in (-3, -1, 1, 3):
            self.assertAlmostEqual(f.edge_pair(k*f.T, False), f.edge_pair(k*f.T, True))
            i = f.HALF+k*f.HOP
            self.assertEqual(a[i], b[i])
            self.assertEqual(abs(a[i]), 12)
        w, error = f.optimal_four(f.spread())
        for centre in (0, -286, *f.CENTRES):
            p = f.read_pairs(old, f.HALF+centre)
            q = f.read_pairs(struck, f.HALF+centre)
            self.assertLess(abs(f.contrast(p, w)), error)
            self.assertEqual(abs(f.contrast(q, w)) > error, centre != 0)
            if centre == -286:
                self.assertAlmostEqual(f.contrast(p, (1, 0)), 0.1046)
                self.assertAlmostEqual(f.contrast(q, (1, 0)), 0.0431)
                self.assertAlmostEqual(f.contrast(q, w), 0.0576364)


if __name__ == "__main__":
    unittest.main()

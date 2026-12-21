# SPDX-License-Identifier: GPL-3.0-only
"""Compare the inverse calculation with the oscillator equations themselves."""

from fractions import Fraction as Q
from math import cos, pi, sqrt
import unittest

import bridge as b


def matrix(instrument):
    d, g = map(sqrt, instrument)
    return ((-d, 0, 0, -g), (0, 0, 0, -g), (0, 0, d, -g), (-g, -g, -g, 0))


def moments(instrument, hit, count):
    """Entry at the bridge of M^k applied to the initial velocity."""
    m = matrix(instrument)
    v = (*hit, 0)
    for _ in range(count):
        yield v[-1]
        v = tuple(sum(a*x for a, x in zip(row, v)) for row in m)


class ThreeStrings(unittest.TestCase):
    def test_bridge_equations(self):
        for setup in (b.A, b.B, b.C, b.D):
            for hit in ((1, 1, 1), (1, 2, 4), (3, 2, 1)):
                modes = b.modes(setup)
                cs = b.coefficients(setup, hit)
                for k, value in enumerate(moments(setup, hit, 8)):
                    actual = sum(c*x**k for x, c in zip(modes, cs))
                    self.assertAlmostEqual(actual, value, places=8)
                for x in modes:
                    # The last component of this eigenvector is 1.
                    m = matrix(setup)
                    v = (*(m[i][-1]/(x-m[i][i]) for i in range(3)), 1)
                    for row, vi in zip(m, v):
                        self.assertAlmostEqual(sum(a*y for a, y in zip(row, v)), x*vi)

    def test_outer_inner(self):
        self.assertEqual(b.pitches(b.A), b.pitches(b.B))
        self.assertEqual(b.pitches(b.C), b.pitches(b.D))
        for setup, ratio in ((b.A, 1), (b.B, 7+4*sqrt(3))):
            cs = b.coefficients(setup, (1, 1, 1))
            self.assertAlmostEqual(abs(cs[0]/cs[1]), ratio)
            self.assertAlmostEqual(cs[3], -cs[0])
            self.assertAlmostEqual(cs[2], -cs[1])

    def test_finite_samples_and_scale(self):
        for setup, centre, hop in ((b.A, 440, 6010), (b.B, 440, 6010),
                                   (b.C, 880, 9607), (b.D, 880, 9607)):
            freqs = b.pitches(setup, centre)
            for hit in ((1, 1, 1), (4, 3, 2), (5, 5, 10)):
                y = b.samples(setup, hit, hop=hop, centre=centre)
                c = b.read_four(freqs, [0.007*s for s in y], hop=hop)
                linear, tau = b.ratios(b.modes(setup), c)
                self.assertAlmostEqual(tau, setup[0]*hit[1]/sum(hit))
                self.assertAlmostEqual(linear, sqrt(setup[0])*(hit[2]-hit[0])/sum(hit))
        with self.assertRaises(ValueError):
            b.read_four((439, 439, 440, 441), (0, 1, 2, 3))

    def test_samples_from_the_wav(self):
        for triple in b.wav_triples(6000):
            self.assertIsNone(b.quantisation_interval(triple, 6000))
        for triple, tau in zip(b.wav_triples(6010), (3, 1)):
            lo, hi = b.quantisation_interval(triple, 6010)
            self.assertLess(lo, tau)
            self.assertGreater(hi, tau)
            self.assertLess(hi-lo, 0.002)
            if tau == 3:
                self.assertGreater(lo, 1.5)  # largest for B at R=2
            else:
                self.assertLess(hi, 1.8)  # smallest for A at R=2

    def test_imbalance_limit(self):
        r = b.LIMIT
        self.assertAlmostEqual(r*r-r-3, 0)
        for x in (1, 2, r-1e-5):
            self.assertGreater(9/(2*x+1), 3*x/(x+2))
        # Choose the second hit's strength to match the first exactly.
        scale = (2*r+1)/(sqrt(3)*(2+r))
        a = b.coefficients(b.A, (r, 1, r))
        c = b.coefficients(b.B, (scale, r*scale, scale))
        for x, y in zip(a, c):
            self.assertAlmostEqual(x, y)
        for k in range(240):
            terms = [cos(2*pi*f*k/240) for f in b.pitches(b.A)]
            self.assertAlmostEqual(sum(t*x for t, x in zip(terms, a)),
                                   sum(t*y for t, y in zip(terms, c)))

    def test_two_bands(self):
        first = b.candidate_shares(b.A, Q(9, 5))
        second = b.candidate_shares(b.C, Q(6, 5))
        self.assertEqual(first, {Q(1, 5), Q(3, 5)})
        self.assertEqual(second, {Q(1, 5), Q(2, 5)})
        self.assertEqual(first & second, {Q(1, 5)})
        self.assertEqual(min(abs(x-y) for x in first for y in second if x != y), Q(1, 5))
        for setup, hit, target in ((b.A, (2, 1, 2), 9/5), (b.B, (1, 3, 1), 9/5),
                                   (b.C, (2, 1, 2), 6/5), (b.D, (3, 4, 3), 6/5)):
            ell, tau = b.ratios(b.modes(setup), b.coefficients(setup, hit))
            self.assertAlmostEqual(ell, 0)
            self.assertAlmostEqual(tau, target)


if __name__ == "__main__":
    unittest.main()

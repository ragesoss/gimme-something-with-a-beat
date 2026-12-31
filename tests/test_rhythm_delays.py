# SPDX-License-Identifier: GPL-3.0-only
"""Study 0e. Check frequency walks, delay budgets and a mixed fourth moment."""

from cmath import exp, pi
from itertools import combinations_with_replacement, product
from math import gcd, prod
import unittest


def correlation(f, *offsets):
    return sum(prod(f[(x+i) % len(f)] for i in offsets) for x in range(len(f)))


def shift(f, k):
    return f[k:] + f[:k]


def support(f):
    n = len(f)
    return {k for k in range(n)
            if abs(sum(a * exp(-2j*pi*k*t/n) for t, a in enumerate(f))) > 1e-6}


class DelayTests(unittest.TestCase):
    def test_no_primitive_frequency(self):
        for p in (3, 5, 7, 11, 13, 17, 19):
            for r in range(1, 9):
                d = 2**(r-1)
                m, span = p*d, 2*p*d//3
                self.assertGreaterEqual(span - d, m//3)
                self.assertGreaterEqual(2*(span-d) + 1, m-d)
                for k in range(2*m):
                    zero = abs(1 + exp(2j*pi*k*d/(2*m))) < 1e-7
                    self.assertEqual(zero, k % 2 == 1 and k % p == 0)

    def test_mixed_walk_modulo_p(self):
        for p in (5, 7, 11, 13):
            for a, b, c in product(range(p), repeat=3):
                e = (-a-b-c) % p
                choices = set(range(p)) - {0, -e % p, (-e-a) % p, c}
                self.assertTrue(choices)
                w = min(choices)
                walk = [w+e, w+e+a, w-c, w, w+e]
                self.assertTrue(all(i % p for i in walk))
                self.assertEqual([(v-u) % p for u, v in zip(walk, walk[1:])],
                                 [a, b, c, e])

    def test_three_filters(self):
        for r in range(2, 9):
            d = 2**(r-1)
            for j in range(1, r):
                h = 2**(j-1)
                self.assertGreaterEqual(2*d - 3*h + 1, h)
                self.assertGreaterEqual(2*d + 1, 3*h)
                for k in range(6*d):
                    z = exp(2j*pi*k/(6*d))
                    p = z**(-d) - 1 + z**d
                    q = 1 + z**(3*h)
                    if k % 2:
                        self.assertGreater(abs(q), 1e-6)
                        if k % 3:
                            self.assertLess(abs(p), 1e-6)
                    else:
                        self.assertLess(abs(p - (1 if k % 3 == 0 else -2)), 1e-6)
                        order = 2*d // gcd(k, 2*d)
                        self.assertEqual(abs(q) < 1e-6, order == 2**j)

    def test_two_anchored_offsets(self):
        # Integer-valued test of the induction step. This fixture was constructed
        # with both primitive frequencies and even coordinates of order four.
        f = [4, 14, 11, 14, 36, 14, 26, 14, 25, 14, 2, 14,
             0, 14, 11, 14, 16, 14, 26, 14, 9, 14, 2, 14]
        g = [f[-t] for t in range(24)]
        self.assertEqual(support(f), {k for k in range(24)
                                      if k == 0 or gcd(k, 24) == 1 or k % 4 == 2})
        for j, k in combinations_with_replacement(range(24), 2):
            self.assertEqual(correlation(f, 0, j, k), correlation(g, 0, j, k))

        def anchor(row):
            # P on corners 1 and 2 at zero, Q on corner 3 at -4, corner 4 at 0.
            return sum((a-b+c)**2 * (a+e) * b for a, b, c, e in
                       zip(shift(row, -4), row, shift(row, 4), shift(row, 2)))

        def expanded(row):
            return sum(s*t*correlation(row, i, j, k, 0)
                       for i, s in [(-4, 1), (0, -1), (4, 1)]
                       for j, t in [(-4, 1), (0, -1), (4, 1)]
                       for k in (-4, 2))

        for row in (f, g):
            self.assertEqual(anchor(row), expanded(row))
        self.assertEqual(anchor(f) - anchor(g), -103680)


if __name__ == "__main__":
    unittest.main()

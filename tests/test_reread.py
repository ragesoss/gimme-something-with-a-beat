# SPDX-License-Identifier: GPL-3.0-only
"""Study 3q. Cross-check the recovered signal and one extra measurement."""
from math import dist, sqrt
from random import Random
import unittest

from dominance import combine, dot, duals
import reread as rr
import ringing as r


class Reread(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = r.Reader(r.EXAMPLE)
        cls.y = r.observations()
        cls.old = r.columns(r.EXAMPLE, notes=())
        cls.pair = rr.smooth_pair()
        cls.dual = duals(cls.old+cls.pair)

    def direct(self, y):
        fit = combine(self.old+self.pair, [dot(y, row) for row in self.dual])
        return dist(fit, y)/sqrt(len(y))

    def test_exact_reconstruction_modulo_the_old_string(self):
        report = self.reader.measure(self.y)
        known, radius = rr.recover(report)
        self.assertLess(radius, 1e-7)
        old = combine(self.old, [dot(self.y, row) for row in duals(self.old)])
        self.assertLess(dist(self.y, combine([known, old], (1, 1))), 1e-10)
        # For nominal paths the projected fit is entirely in the known span.
        for h, err in self.reader.errors(report).items():
            if h is None:
                continue
            pair = r.columns(r.EXAMPLE, notes=(h,))[2:]
            test = rr.query(report, pair)
            self.assertIsNone(test.direction)
            self.assertAlmostEqual(sqrt(test.error2), err, places=11)

    def test_opposite_verdicts_on_identical_reports(self):
        q = rr.query(self.reader.measure(self.y), self.pair)
        self.assertAlmostEqual(q.gain, .0135043393554, places=12)
        self.assertAlmostEqual(rr.rms(q.direction), 1, places=12)
        for col in rr.basis()[0]:
            self.assertAlmostEqual(r.dot(col, q.direction), 0, places=12)
        reports = []
        for sign, expected in [(1, .109383638894), (-1, .110121898503)]:
            y = combine((self.y, q.direction), (1, sign*.003))
            report = self.reader.measure(y)
            reports.append(report)
            query = rr.query(report, self.pair)
            self.assertAlmostEqual(query.radius, .003, places=12)
            before = query.bounds()
            self.assertLess(before[0], .11)
            self.assertGreater(before[1], .11)
            value = r.dot(y, query.direction)
            self.assertAlmostEqual(value, sign*.003, places=12)
            low, high = query.bounds(value)
            self.assertEqual((low < .11, high < .11), (sign > 0, sign > 0))
            self.assertLess(low, self.direct(y))
            self.assertLess(self.direct(y), high)
            self.assertAlmostEqual(self.direct(y), expected, places=11)
        a, b = reports
        self.assertLess(dist(a.signed, b.signed), 1e-13)
        self.assertAlmostEqual(a.energy, b.energy, places=13)

    def test_other_completions(self):
        rng = Random(431)
        for noise in (.001, .03, .2):
            y = [s+rng.uniform(-noise, noise) for s in self.y]
            q = rr.query(self.reader.measure(y), self.pair)
            value = r.dot(y, q.direction)
            actual = self.direct(y)
            lo, hi = q.bounds(value)
            self.assertLessEqual(q.bounds()[0], lo)
            self.assertLessEqual(lo, actual)
            self.assertLessEqual(actual, hi)
            self.assertLessEqual(hi, q.bounds()[1])
            self.assertAlmostEqual(hi**2-lo**2, q.radius**2, places=12)

    def test_best_shared_direction_can_miss_a_decision(self):
        focus = rr.query(self.reader.measure(self.y), self.pair).direction
        second = combine((self.y, focus), (1, -.003))
        report = self.reader.measure(second)
        queries = rr.menu(report)
        uncertain = {h for h, q in queries.items() if q.bounds()[0] <= .11 < q.bounds()[1]}
        self.assertEqual(uncertain, {(1, 30, 210), (2, 30, 210)})
        w, share = rr.shared(queries.values())
        self.assertAlmostEqual(rr.rms(w), 1, places=12)
        for col in rr.basis()[0]:
            self.assertAlmostEqual(r.dot(w, col), 0, places=12)
        self.assertAlmostEqual(share, .720240671325, places=11)
        # Verify the eigenvector equation directly in waveform space.
        rows = [tuple(q.gain*x for x in q.direction) for q in queries.values()]
        trace = sum(r.dot(t, t) for t in rows)
        product = combine(rows, [r.dot(w, t) for t in rows])
        self.assertLess(dist(product, [trace*share*x for x in w]), 1e-11)
        self.assertGreater(share, .5)
        c = r.dot(second, w)
        v = combine((second, self.y), (1, -1))
        twin = combine((self.y, w, v), (1, 2*r.dot(w, v), -1))
        twin_report = self.reader.measure(twin)
        self.assertAlmostEqual(r.dot(twin, w), c, places=12)
        self.assertAlmostEqual(twin_report.energy, report.energy, places=12)
        self.assertLess(dist(twin_report.signed, report.signed), 1e-12)
        self.assertAlmostEqual(self.direct(twin), .109570692394, places=11)
        self.assertLess(self.direct(twin), .11)
        self.assertGreater(self.direct(second), .11)
        one, two = queries[1, 30, 210], queries[2, 30, 210]
        lo, hi = one.bounds(c, w)
        self.assertLess(lo, self.direct(twin))
        self.assertGreater(hi, self.direct(second))
        self.assertLess(two.bounds(c, w)[1], .11)
        self.assertLess(two.bounds(r.dot(second, focus), focus)[1], .11)
        self.assertGreater(one.bounds(r.dot(second, focus), focus)[0], .11)

    def test_bad_reports(self):
        signed = self.reader.measure(self.y).signed
        with self.assertRaises(ValueError):
            rr.recover(r.Report(0., signed))
        with self.assertRaises(ValueError):
            rr.recover(r.Report(1., signed[:-1]))


if __name__ == '__main__':
    unittest.main()

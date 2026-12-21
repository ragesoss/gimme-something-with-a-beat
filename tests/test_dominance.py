# SPDX-License-Identifier: GPL-3.0-only
"""Independent forward checks for the two fading strings in Study 3b."""

import cmath
from math import cos, exp, hypot, sqrt, tau
import unittest

import dominance as d


def bins(x):
    # A direct complex DFT on the central frame. The fitter uses real rows.
    start = (len(x)-d.FRAME)//2
    win = [x[start+j]*(0.5-0.5*cos(tau*j/d.FRAME)) for j in range(d.FRAME)]
    return [sum(y*cmath.exp(-1j*tau*k*j/d.FRAME) for j, y in enumerate(win))
            for k in d.BINS]


def energy(z):
    return sum(abs(x)**2 for x in z)


def margins(y, a, b):
    z, target, partner = map(bins, (y, a, b))
    residual = [x-u for x, u in zip(z, partner)]
    return tuple((energy(partner)-energy(v))/energy(z) for v in (residual, target))


def rms(y, a, b):
    return sqrt(sum((x-u-v)**2 for x, u, v in zip(y, a, b))/len(y))


class FixedModels(unittest.TestCase):
    def test_both_endpoints_fit_raw_samples_and_reach_the_bound(self):
        for length in (d.SHORT, d.LONG):
            y = d.read(550, length)
            for slopes in (False, True):
                r = d.fit(y, slopes=slopes)
                cols = d.design(length, slopes=slopes)
                half = len(cols)//2
                for side in (-1, 1):
                    coeff = r.endpoint(side)
                    a = d.combine(cols[:half], coeff[:half])
                    b = d.combine(cols[half:], coeff[half:])
                    self.assertAlmostEqual(rms(y, a, b), 25, places=6)
                    self.assertAlmostEqual(margins(y, a, b)[0],
                                           r.margin+side*r.width, places=6)

    def test_slider_and_exact_tie_thresholds(self):
        for length, threshold in ((d.SHORT, 24), (d.LONG, 89)):
            y = d.read(550, length)
            r = d.fit(y)
            self.assertTrue(threshold-1 < r.tie_rms < threshold)
            tie = d.fit(y, rms=r.tie_rms)
            self.assertAlmostEqual(tie.width, abs(tie.margin))
            for limit, answer in ((threshold-1, "B"), (threshold, "open")):
                fit = d.fit(y, rms=limit)
                self.assertEqual(d.verdict(fit.margin, fit.width), answer)
            flexible = d.fit(y, slopes=True, rms=1)
            self.assertLess(flexible.tie_rms, 1)
            self.assertEqual(d.verdict(flexible.margin, flexible.width), "open")

    def test_calibration_must_attach_rates_to_strings(self):
        y = d.read(550, d.LONG)
        result = d.fit(y)
        swapped = d.fit(y, d.MODES[::-1])
        self.assertAlmostEqual(result.residual, swapped.residual)
        self.assertGreater(result.margin-result.width, 0)
        self.assertLess(swapped.margin+swapped.width, 0)

    def test_distinct_failure_cases(self):
        y = d.read(550, d.SHORT)
        with self.assertRaisesRegex(ValueError, "incompatible"):
            d.fit(y, rms=0.01)
        with self.assertRaisesRegex(ValueError, "unresolved rank"):
            d.fit(y, (d.MODES[0], d.MODES[0]))
        with self.assertRaisesRegex(ValueError, "no measured power"):
            d.fit([0]*d.FRAME)
        with self.assertRaises(ValueError):
            d.read(10, d.SHORT)
        with self.assertRaises(ValueError):
            d.read(1650, d.SHORT)


class RateAndPitchTests(unittest.TestCase):
    def test_time_table_and_conservative_answers(self):
        answers = [""]*4
        for ms in range(200, 601, 50):
            short = d.fit(d.read(ms, d.SHORT))
            long = d.fit(d.read(ms, d.LONG))
            cols = [(short.margin, short.width)]
            cols.extend((long.margin, w) for w in (long.width, *d.uncertain(long)))
            for j, (m, w) in enumerate(cols):
                answers[j] += {"open": "?", "A": "A", "B": "B"}[d.verdict(m, w)]
        self.assertEqual(answers, ["AA??????B", "AAA?BBBBB", "AA???BBBB", "AA????BBB"])

    def test_perturbed_frequencies_rates_phases_and_structured_errors(self):
        for i, delta in enumerate((0.01, -0.01, 0.004)):
            n = d.SHORT
            a, b, y = [], [], []
            for t in d.times(n):
                a.append(2500*exp(-(4+0.02)*t)*cos(tau*(440+delta)*t+0.7))
                b.append(3300*exp(-(1-0.02)*t)*cos(tau*(440-delta)*t-0.2*i))
                y.append(a[-1]+b[-1]+23*cos(tau*441*t))
            result = d.fit(y, rms=50)
            for actual, bound in zip(margins(y, a, b), d.uncertain(result)):
                self.assertLessEqual(abs(actual-result.margin), bound)
        # A failed sufficient condition must not return a decided sign.
        wide, _ = d.uncertain(result, hz=1.3)
        self.assertEqual(wide, float("inf"))

    def test_free_slope_exchange(self):
        for n, upper in ((d.SHORT, 0.3), (d.LONG, 2.8)):
            y, a, b = d.exchange(n=n)
            error, share, stems = d.compare(y, a, b)
            self.assertLess(error, upper)
            self.assertAlmostEqual(share, 0.3086, places=4)
            self.assertAlmostEqual(stems, 0.3086, places=4)
            self.assertTrue(all(m < 0 for m in margins(y, a, b)))
            self.assertGreater(d.compare(*d.exchange(n=n, slope=0))[0], 25)

    def test_bounded_slope_flip_and_difference_between_scores(self):
        y = d.read(550, d.LONG)
        self.assertGreater(d.slope_budget(y, 487)[0], 0)
        lower, model = d.slope_budget(y, 488)
        _, rates = model
        self.assertLessEqual(max(hypot(*rates[:2]), hypot(*rates[2:])), 488)
        a, b = d.stems(len(y), model)
        self.assertLess(rms(y, a, b), 25)
        proxy, separate = margins(y, a, b)
        self.assertLessEqual(lower, proxy)
        self.assertLess(proxy, 0)
        self.assertGreater(separate, 0)


if __name__ == "__main__":
    unittest.main()

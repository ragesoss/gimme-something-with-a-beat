# SPDX-License-Identifier: GPL-3.0-only
"""Independent fits and continuous enclosures for Study 3c."""

from fractions import Fraction as Q
from math import cos, factorial, log, sin, sqrt, tau
from pathlib import Path
import re
import struct
import unittest
import wave

import contact as c
from dominance import combine, dot, duals


def direct(clip, who=None, q=1, ms=0, rise=0):
    """Fit ordinary trigonometric columns by QR, from physical times in ms."""
    y = c.readings(clip)
    columns = []
    for h, s, r in (c.MODES[:2] if clip == 1 else c.MODES):
        for fun in (cos, sin):
            col = []
            for k in range(len(y)):
                t = 50+1000*k/48
                x = max(0, t-ms)
                loss = x*x/(2*rise) if x < rise else x-rise/2
                gain = float(q)**(0.048*loss) if s == who else 1
                col.append(float(r)**k*fun(tau*440*h*t/1000)*gain)
            columns.append(col)
    fitted = combine(columns, [dot(w, y) for w in duals(columns)])
    return sqrt(sum((a-b)**2 for a, b in zip(y, fitted))/len(y))


class PolynomialChecks(unittest.TestCase):
    def test_basis_subdivision_and_hidden_root(self):
        # An isolated zero at 1/3 has no dyadic interval of witnesses.
        power = c.polynomial([(3*i-1)**2 for i in range(3)])
        self.assertEqual(power, (2, -12, 18))
        row = c.bernstein(power, Q(0), Q(1))
        self.assertEqual(row, (4, -8, 16))
        self.assertEqual(c.halves(row), ((16, -8, 4), (4, 16, 64)))
        self.assertEqual(list(c.feasible(row, Q(0), Q(1))), [])
        with self.assertRaises(c.Unresolved):
            c.verify(tuple((x,) for x in row), 41, Q(1, 2), Q(1, 2), Q(1, 2), Q(1), ())

    def test_exact_interpolation_off_grid(self):
        # Evaluate the unexpanded determinant directly with a common
        # denominator per row. Check the full value including both scales.
        gap, q, v = 36, Q(7, 10), Q(9, 10)
        p = c.surface(2, "A", gap)
        self.assertEqual((len(p), len(p[0])), (77, 9))
        rows = []
        den = v.denominator*q.denominator**(47-gap)
        for k, (row, y) in enumerate(zip(c.design(c.MODES), c.readings(2))):
            factor = v*q**(k-gap-1) if k > gap else 1
            rows.append([x*(den*factor if i in (0, 1, 4, 5) else den)
                         for i, x in enumerate(row)]+[den*y])
        g = c.gram([[int(x) for x in row] for row in rows])
        g[-1][-1] -= 49*(den*25)**2
        value = c.at(c.slice_at(p, q), v)
        scale = factorial(76)*factorial(8)*q.denominator**76*v.denominator**8
        self.assertEqual(value*den**18, c.det(g)*scale)

    def test_tick_rounding_across_gaps(self):
        for q in (c.FAST, c.NOMINAL, c.SLOW):
            for gap in c.GAPS:
                for v in (q, (1+q)/2, Q(1)):
                    a, b = [c.tick_at(gap, q, v, up) for up in (False, True)]
                    t = 500+(gap+1-log(v)/log(q))*10000/48
                    self.assertLessEqual(a-1e-8, t)
                    self.assertLessEqual(t, b+1e-8)
                    self.assertLessEqual(b-a, 1)
            self.assertEqual(c.tick_at(36, q, q, True), 8000)
            self.assertEqual(c.tick_at(47, q, Q(1), False), 10500)

    def test_rank_and_inputs(self):
        with self.assertRaisesRegex(ValueError, "rank"):
            c.table(c.readings(1), (c.MODES[0],)*2, "A", 36)
        with self.assertRaises(ValueError):
            c.table(c.readings(2), c.MODES, "A", 35)
        with self.assertRaises(ValueError):
            c.windows(2, "A", c.NOMINAL, drift=0)
        with self.assertRaises(c.Unresolved):
            c.calibration([0, 0, 0])
        with self.assertRaises(c.Unresolved):
            c.timing(((), ()))


class SoundChecks(unittest.TestCase):
    def test_signs_against_real_time_qr(self):
        for clip, expected in enumerate((18.9914, 82.9216, 0.2802), 1):
            mse = c.ringing(c.readings(clip), c.MODES[:2] if clip == 1 else c.MODES)
            self.assertAlmostEqual(sqrt(mse), expected, places=4)
            self.assertAlmostEqual(sqrt(mse), direct(clip), places=7)
            for who in ("A", "B"):
                for gap in (36, 42, 43, 44, 45, 47):
                    p = c.surface(clip, who, gap)
                    if gap == 47:  # v is the only observable attenuation
                        self.assertEqual(len(p), 1)
                    for q in (c.NOMINAL, Q(3, 4)):
                        for v in (q, (q+1)/2, Q(9, 10), Q(1)):
                            ms = 50+(gap+1-log(v)/log(q))*1000/48
                            actual = direct(clip, who, q, ms)
                            self.assertEqual(c.at(c.slice_at(p, q), v) <= 0, actual <= 25)

    def test_fundamental_and_control(self):
        for clip, a, b in ((1, 8647, 10256), (3, 10056, 10419)):
            for who, left in (("A", a), ("B", b)):
                self.assertEqual(c.windows(clip, who),
                                 (((left, 10500),), ((left-1, 10500),)))
                self.assertAlmostEqual(direct(clip, who, c.FAST, 1050), direct(clip))
        for q in (c.NOMINAL, None):
            self.assertEqual(c.windows(2, "B", q), ((), ()))

    def test_calibration_and_transfer(self):
        y = c.calibration_counts()
        self.assertEqual(y, (5873, -3360, 2662))
        inside, outside = c.calibration(y)
        self.assertEqual(inside, (Q("0.635980"), Q("0.695969")))
        self.assertEqual(outside, (Q("0.635979"), Q("0.695970")))
        for q in inside+outside:
            cols = [[(-r**3)**k for k in range(3)] for r in (0.92*float(q), 0.98)]
            fitted = combine(cols, [dot(w, y) for w in duals(cols)])
            self.assertEqual(sum((a-b)**2 for a, b in zip(fitted, y)) <= 3*25**2,
                             q in inside)

    def test_all_timings_and_listening_menu(self):
        page = (Path(c.__file__).parent/"listen.html").read_text(encoding="utf-8")
        menu = re.findall(r'<option value="(\d+),(\d+)">', page)
        cases = [({}, 9344, 9991, False), (dict(drift=0), 9502, 9936, True),
                 (dict(drift=Q("0.02")), 9470, 9948, True),
                 (dict(drift=Q("0.03")), 9452, 9953, False),
                 (dict(fixed=c.NOMINAL), 9544, 9915, True)]
        self.assertEqual(menu, [(str(a), str(b)) for _, a, b, _ in cases])
        for kwargs, a, b, possible in cases:
            result = c.windows(2, "A", **kwargs)
            self.assertEqual(result, (((a, b),), ((a-1, b+1),)))
            middle, low, high = c.timing(result)
            self.assertEqual(middle, Q(a+b, 20))
            self.assertEqual(high-low, Q(1, 10))
            self.assertTrue(high <= 25 if possible else low > 25)

    def test_uncertain_rise_time_defeats_exact_transfer(self):
        start, q, mse = c.ramp_witness()
        lo, hi = c.calibration(c.calibration_counts())[0]
        self.assertTrue(lo <= q <= hi)
        self.assertLess(mse, 25**2)
        self.assertLess(direct(2, "A", q, float(start), 20), sqrt(mse))
        # A 1 ms ramp from 993 to 994 ms acts like a step at the midpoint.
        self.assertEqual((993-start)/2, 26+Q(1, 12))
        self.assertTrue(any(a <= 9935 <= b for a, b in c.inner(2, "A", lo)))
        self.assertAlmostEqual(direct(2, "A", lo, 993, 1), direct(2, "A", lo, 993.5))
        self.assertLess(direct(2, "A", lo, 993, 1), 25)

    def test_extra_reading_during_press(self):
        gaps = c.probe_gaps()
        self.assertEqual(set(gaps), set(range(23160, 23641)))
        self.assertEqual(max(gaps, key=lambda i: abs(gaps[i])), 23395)
        self.assertAlmostEqual(gaps[23395], 46.231, places=3)
        self.assertAlmostEqual(gaps[23400], 18.955, places=3)
        self.assertAlmostEqual(gaps[23200], 0.742, places=3)
        with wave.open(str(Path(c.__file__).parent/"audio"/"03-contact.wav"), "rb") as f:
            f.setpos(40800+23160)  # clip 2 starts after 1.5 s of music and 0.2 s of silence
            counts = struct.unpack("<481h", f.readframes(481))
        for i, y in enumerate(counts, 23160):
            t = i/24000
            # Independent expression for the extra exponent relative to a step.
            u = (i-23400)/500
            extra = (0.96-2*abs(u))**2/(8*0.96)
            a = sum(level*float(r)**(48*t)*cos(tau*440*h*t+phase)
                    for (h, _, r), level, phase in zip(c.MODES[::2], (8000, 6000), (0, 1.3)))
            b = 2800*0.98**(48*t)*cos(tau*440*t+0.3) + 2100*0.99**(48*t)*cos(tau*880*t-0.2)
            gradual = a*(2/3)**(max(0, u)+extra) + b
            self.assertEqual(round(gradual+gaps[i]), y)

    def test_shortest_detectable_rise(self):
        limit, frame = c.probe_limit(20)
        self.assertEqual(frame, 23395)
        self.assertAlmostEqual(limit, 17.361482, places=6)
        # Fit neither waveform. Compare their predictions over the entire
        # grid directly, on both sides of the inverse calculation.
        for ms, expected in (("17.3", 39.854), ("17.4", 40.091)):
            gaps = c.probe_gaps(Q(ms))
            self.assertAlmostEqual(max(map(abs, gaps.values())), expected, places=3)
            self.assertAlmostEqual(abs(gaps[frame]), expected, places=3)
        self.assertAlmostEqual(max(map(abs, c.probe_gaps(limit).values())), 40)
        self.assertIsNone(c.probe_limit(25))
        self.assertEqual(c.probe_limit(0), (0, 23400))
        with self.assertRaises(ValueError):
            c.probe_limit(-1)
        with self.assertRaises(ValueError):
            c.probe_gaps(21)

    def test_continuous_probe_bound(self):
        # Compare rational powers by raising both sides to a common denominator.
        start, split, midpoint = Q("0.965"), Q("0.9745"), Q("0.975")
        for t, peak, bounds, change in (
            (start, split, (169, 906), Q("0.043")),
            (split, midpoint, (162, 889), Q("0.0475")),
        ):
            elapsed = 48*t
            for r, level, upper in zip((Q("0.92"), Q("0.96")), (8000, 6000), bounds):
                self.assertLess(r**elapsed.numerator, Q(upper, level)**elapsed.denominator)
            loss = c.ramp_exponent(48*(peak-start), 96*(midpoint-start))
            self.assertGreater(c.NOMINAL**loss.numerator, (1-change)**loss.denominator)
            self.assertLess(sum(bounds)*change, 50)


if __name__ == "__main__":
    unittest.main()

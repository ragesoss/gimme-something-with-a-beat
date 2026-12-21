# SPDX-License-Identifier: GPL-3.0-only
"""Forward calculations and an independent high-precision check for Study 3d."""

from decimal import Decimal as D, localcontext
from itertools import product
from math import cos, pi, sqrt, tau
from pathlib import Path
import re
import struct
import unittest
import wave

import phase as p

ROOT = Path(p.__file__).parent


def raw(positions):
    with wave.open(str(ROOT/"audio"/"03-contact.wav"), "rb") as f:
        readings = []
        for i in positions:
            f.setpos(40800+i)
            readings.append(struct.unpack("<h", f.readframes(1))[0])
    return tuple(readings)


def forward(i, gradual, phases):
    t = i/24000
    loss = max(0, t-.975)
    if gradual and .965 < t < .985:
        loss = (t-.965)**2/.04
    return sum(level*r**(t*48)*cos(tau*hz*t+phase)*((2/3)**(48*loss) if j%2 == 0 else 1)
               for j, (level, hz, r, phase) in enumerate(zip(
                   (8000, 2800, 6000, 2100), (440, 440, 880, 880),
                   (.92, .98, .96, .99), phases)))


class DesignTests(unittest.TestCase):
    def test_real_frames(self):
        self.assertEqual(len(p.NEW), 480)
        self.assertEqual(set(p.NEW), set(range(23160, 23641))-{23200})
        self.assertEqual(raw(p.OLD), p.readings(2))
        self.assertEqual(raw([231, 23177, 23395]), (-4387, 2433, 2346))
        frames = p.NEW+p.OLD+(231,)
        self.assertEqual(raw(frames), tuple(round(forward(i, False, p.PHASES)) for i in frames))
        with self.assertRaises(ValueError):
            p.row(191, True)

    def test_phase_arcs(self):
        for degrees, expected in ((0, 46.23100), (.099, 40.04007), (.1, 39.97754)):
            self.assertAlmostEqual(p.arc_gap({23395: 1}, degrees*pi/180), expected, places=5)
        # Direct cosines at all corners attain the bounds on this combination.
        for gradual in (False, True):
            scores = []
            for changes in product((-pi/1800, pi/1800), repeat=4):
                phases = tuple(x+d for x, d in zip(p.PHASES, changes))
                scores.append((100*forward(23395, gradual, phases)
                               +forward(231, gradual, phases))/101)
            lo, hi = p.phase_range({23395: 100/101, 231: 1/101}, gradual, p.TENTH)
            self.assertAlmostEqual(lo, min(scores))
            self.assertAlmostEqual(hi, max(scores))
        self.assertAlmostEqual(p.arc_gap({23395: 100, 231: 1}, p.TENTH), 40.150196, places=6)
        # The maximum can also be inside an arc.
        self.assertEqual(p.max_cosine(tau+.01, .02), 1)
        with self.assertRaises(ValueError):
            p.phase_range(p.PAIR, False, -.01)

    def test_phase_only_rivals(self):
        y = raw(p.OLD)
        for shifts, limit, expected in (((-p.TENTH, -p.TENTH, p.TENTH, -p.TENTH), 6.4, 39.977537),
                                        ((0, 0, 0, -.007), 8.1, 28.299057)):
            rivals = p.opposed_phases(shifts)
            rms, gap, frame = p.compare(rivals, y)
            self.assertLess(max(rms), limit)
            self.assertEqual(frame, 23395)
            self.assertAlmostEqual(gap, expected, places=6)
            scores = []
            for r in (0, 1):
                phases = [a+(-1)**r*b for a, b in zip(p.PHASES, shifts)]
                err = sum((forward(i, r, phases)-v)**2 for i, v in zip(p.OLD, y))
                self.assertAlmostEqual(sqrt(err/49), rms[r])
                scores.append([forward(i, r, phases) for i in p.NEW])
            self.assertAlmostEqual(max(abs(a-b) for a, b in zip(*scores)), gap)

    def test_even_an_exact_single_can_fail(self):
        overlap, rms = p.single_check(raw(p.OLD))
        self.assertGreater(overlap, 1.14)
        self.assertLess(rms, 24.38)

    def test_contrasts_and_page(self):
        y = raw(p.OLD)
        fits = tuple(p.fit(r, y) for r in (False, True))
        page = (ROOT/"listen.html").read_text()
        for name, weights in [('solo', {23395: 1}), ('before', {23395: 1, 23176: -1}),
                              ('pair', p.PAIR), ('after', {23395: 1, 23178: -1}),
                              ('five', p.FIVE)]:
            values = [float(x) for x in re.search(name+r': \[([^\]]+)\]', page)[1].split(',')]
            scale = sum(map(abs, weights.values()))
            exact = [v/scale for fit in fits for v in fit.interval(weights)]
            self.assertEqual(values, [round(v, 5) for v in exact])
            # Rounding cannot change the decision at any selectable value.
            for k in range(201):
                self.assertEqual(values[0]-values[3] > k/5, exact[0]-exact[3] > k/5)
        best = max((p.margin(fits, {23395: 1, i: -1}), i) for i in p.NEW if i != 23395)
        self.assertEqual(best[1], 23177)
        self.assertAlmostEqual(best[0], 20.553699, places=6)
        with self.assertRaises(ValueError):
            p.fit(True, y, 0)


# Independently rebuild the design, form the Gram matrix and solve for
# the centre and the width by elimination. No machine trig or QR here.
def cosine(x):
    term = total = D(1)
    for k in range(1, 40):
        term *= -x*x/(2*k*(2*k-1))
        total += term
    return total


def decimal_row(frame, rise):
    pi = D('3.1415926535897932384626433832795028841971693993751')
    t = D(frame)/24000
    exponent = max(0, t-D('.975'))
    if rise and D('.965') < t < D('.985'):
        exponent = (t-D('.965'))**2/D('.04')
    result = []
    for j, r in enumerate(('.92', '.98', '.96', '.99')):
        cycles = 440*(1+j//2)*t
        angle = 2*pi*(cycles-cycles.to_integral_value())
        scale = D(r)**(48*t)
        if j%2 == 0:
            scale *= (D(2)/3)**(48*exponent)
        result.extend((scale*cosine(angle), scale*cosine(pi/2-angle)))
    return result


def inner(x, y):
    return sum(a*b for a, b in zip(x, y))


def solve(matrix, rhs):
    rows = [r+[y] for r, y in zip(matrix, rhs)]
    for k in range(len(rows)):
        rows[k] = [x/rows[k][k] for x in rows[k]]
        for j in range(len(rows)):
            if j != k:
                rows[j] = [x-rows[j][k]*v for x, v in zip(rows[j], rows[k])]
    return [r[-1] for r in rows]


class PrecisionTests(unittest.TestCase):
    def test_full_window_bracket(self):
        with localcontext() as ctx:
            ctx.prec = 40
            y = raw(p.OLD)
            edges, predictions = [], []
            for r in (0, 1):
                x = [decimal_row(i, r) for i in p.OLD]
                cols = list(zip(*x))
                gram = [[inner(a, b) for a in cols] for b in cols]
                centre = solve(gram, [inner(a, y) for a in cols])
                budget = 175**2-sum((inner(a, centre)-v)**2 for a, v in zip(x, y))
                z = {i: decimal_row(i, r) for i in p.NEW}
                weights = [sum(z[i][j]*w for i, w in p.FIVE.items())/999999 for j in range(8)]
                radius = (budget*inner(weights, solve(gram, weights))).sqrt()
                edges.append(inner(weights, centre)+(1 if r else -1)*radius)
                coeff = list(map(lambda v: D(str(v)), p.RIVALS[r]))
                self.assertLess(sum((inner(a, coeff)-v)**2 for a, v in zip(x, y)), 175**2)
                predictions.append([inner(a, coeff) for a in z.values()])
            lower = edges[0]-edges[1]
            upper = max(abs(a-b) for a, b in zip(*predictions))
            self.assertTrue(D('22.3026998') < lower <= upper < D('22.3027023'))
            fits = tuple(p.fit(r, y) for r in (0, 1))
            self.assertAlmostEqual(p.margin(fits, p.FIVE), float(lower), places=8)
            self.assertAlmostEqual(p.compare(p.RIVALS, y)[1], float(upper), places=8)


if __name__ == "__main__":
    unittest.main()

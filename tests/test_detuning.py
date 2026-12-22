# SPDX-License-Identifier: GPL-3.0-only
"""Study 3e. Rebuild the carriers in physical time and test both sides."""

from fractions import Fraction
from math import cos, hypot, sin, sqrt, tau
from pathlib import Path
import struct
import unittest
import wave

import detuning as d
from dominance import combine, dot, duals, norm
from phase import OLD, NEW, PAIR, FIVE


def raw(frames):
    with wave.open(str(Path(d.__file__).parent/"audio"/"03-contact.wav"), "rb") as f:
        samples = []
        for i in frames:
            f.setpos(40800+i)
            samples.append(struct.unpack("<h", f.readframes(1))[0])
        return samples


def physical(frame, rise, offsets):
    """Ordinary sinusoids. The reference phase is at the start of the note."""
    t = frame/24000
    loss = max(0, t-.975)
    if rise and .965 < t < .985:
        loss = (t-.965)**2/.04
    result = []
    for i, rate in enumerate((.92, .96, .98, .99)):
        angle = tau*(440+offsets[i//2])*(1+i%2)*t
        scale = rate**(48*t)*((2/3)**(48*loss) if i < 2 else 1)
        result.extend((scale*cos(angle), scale*sin(angle)))
    return result


def fit(rise, offsets):
    x = list(zip(*(physical(i, rise, offsets) for i in OLD)))
    inv = duals(x)
    y = raw(OLD)
    c = [dot(v, y) for v in inv]
    error = sum((a-b)**2 for a, b in zip(y, combine(x, c)))
    return c, inv, sqrt(175**2-error)


def edge(rise, offsets, weights):
    """Explicitly move the fitted waveform to the claimed boundary."""
    c, inv, rho = fit(rise, offsets)
    rows = [physical(i, rise, offsets) for i in weights]
    w = [v/sum(map(abs, weights.values())) for v in weights.values()]
    z = combine(rows, w)
    u = combine(inv, z)
    move = (2*rise-1)*rho/norm(u)
    alt = [a+move*dot(v, u) for a, v in zip(c, inv)]
    err = sum((dot(physical(i, rise, offsets), alt)-b)**2 for i, b in zip(OLD, raw(OLD)))
    if abs(err-175**2) > .0001:
        raise ArithmeticError("wrong residual on boundary")
    return dot(z, alt)


class UncertainTunings(unittest.TestCase):
    def test_interpolation_and_clip(self):
        lag = Fraction(4*24000, 440)
        self.assertEqual(23395-lag, (2*23176+9*23177)/Fraction(11))
        values = raw(d.THREE)
        self.assertEqual(dot(d.THREE.values(), values), -287)
        self.assertGreater(-287, -531)
        self.assertLess(440*(2**(5/1200)-1), d.WIDE)
        self.assertGreaterEqual(d.RULES[-1][0], max(d.INNER))

    def test_tuning_derivatives(self):
        frames = (1200, 21200, 23177, 23395, 25200)
        for rise in (False, True):
            for side in (0, 1):
                for offset in (-1.28, -.006, .012):
                    blocks = [d.block(rise, side, offset+delta, frames)
                              for delta in (-1e-5, 0, 1e-5)]
                    for left, centre, right in zip(*blocks):
                        for j in (0, 1):
                            for a, b, expected in zip(left[j], right[j], centre[2+j]):
                                self.assertAlmostEqual((b-a)/2e-5, expected, places=7)
                        for i, x in enumerate(centre[4]):
                            approx = [((left[j][i]+right[j][i])-2*centre[j][i])/1e-10
                                      for j in (0, 1)]
                            self.assertAlmostEqual(hypot(*approx), x, delta=1e-5)

    def test_continuous_squares(self):
        for rise in (False, True):
            d.cover(rise, d.WIDE)
            for case in d.RULES:
                d.cover(rise, *case)
        with self.assertRaisesRegex(ValueError, "unresolved"):
            d.cover(False, .00318, PAIR, -54.5, depth=12)
        with self.assertRaises(ValueError):
            d.interval(False, (.1, .1), PAIR)

    def test_failures_and_intervals(self):
        self.assertLess(edge(False, (.00036, -.00318), PAIR)-10, -54.5)
        for weights, a, b, expected in (
            (PAIR, (.00028, -.00549), (.00269, -.00549), 19.999872),
            (FIVE, (.00426, -.02160), (.00659, .00069), 19.999724),
            (d.THREE, (-.00130, -.02599), (.00194, -.01969), 20.018642),
        ):
            step = edge(False, a, weights)
            rise = edge(True, b, weights)
            self.assertAlmostEqual(d.interval(False, a, weights)[0], step, places=7)
            self.assertAlmostEqual(d.interval(True, b, weights)[1], rise, places=7)
            self.assertAlmostEqual(step-rise, expected, delta=.00001)
        self.assertGreater(step-10, -531/22)
        self.assertLess(rise+10, -531/22)

    def test_nominal_candidates(self):
        candidates = {tuple(sorted([i, j])) for gap, i, j in d.replies(d.NOMINAL_PAIR, {})
                      if gap <= 0}
        self.assertEqual(candidates, {(23176, 23394), (23177, 23395)})
        for i, j in candidates:
            w = {i: -1, j: 1}
            self.assertGreater(edge(False, (0, 0), w)-edge(True, (0, 0), w), 20)

    def test_adaptive_failure(self):
        for tunings, minimum in [(d.ADVERSE, .00105297), (d.SHARED, .06092459)]:
            count, worst = 0, (float("inf"),)
            for reply in d.replies(tunings, d.REPLIES):
                count += 1
                worst = min(worst, reply)
            self.assertEqual(count, len(NEW)*(len(NEW)-1))
            self.assertEqual(worst[1:], (23177, 23395))
            self.assertAlmostEqual(worst[0], minimum, places=7)
        with self.assertRaises(ValueError):
            d.condition((0, (1, 0)), 12)

    def test_tightest_two_answers_are_both_possible(self):
        # No conditioning formula. Fit actual quadratures to the two
        # chosen signal values and check the old residual budget directly.
        for rise, offsets in enumerate(d.ADVERSE):
            c, inv, rho = fit(rise, offsets)
            x = [physical(i, rise, offsets) for i in (23177, 23395)]
            vectors = [combine(inv, row) for row in x]
            for sign in (1, -1):
                # For the step the first true value must be low to make
                # the second small. The rise uses the opposite ends.
                first, second = 2430-sign*10, 2320.725+sign*10
                shifts = [a-dot(b, c) for a, b in zip((first, second), x)]
                move = combine(duals(vectors), shifts)
                if norm(move) <= rho:
                    break
            self.assertLess(norm(move), rho)
            alt = [a+dot(v, move) for a, v in zip(c, inv)]
            for i, value in zip((23177, 23395), (first, second)):
                self.assertAlmostEqual(dot(physical(i, rise, offsets), alt), value)
            err = sum((dot(physical(i, rise, offsets), alt)-v)**2 for i, v in zip(OLD, raw(OLD)))
            self.assertLess(err, 175**2)


if __name__ == "__main__":
    unittest.main()

# SPDX-License-Identifier: GPL-3.0-only
"""Study 3k. Check the covers and an independent waveform calculation."""

from fractions import Fraction as Q
from itertools import combinations
import json
from math import cos, sin, tau
from pathlib import Path
import unittest

import fixed_press as fixed
import minimum_press as m
import press_bounds as b


class Minimum(unittest.TestCase):
    def test_angle_constant(self):
        # Machin's formula, with the first omitted terms bounding the tails.
        def arctan(n):
            return sum(Q((-1)**(k//2), k*n**k) for k in range(1, 51, 2))

        pi = 16*arctan(5)-4*arctan(239)
        error = Q(20, 51*5**51)
        self.assertLess(b.PI, pi-error)
        self.assertLess(pi+error, b.PI+Q(1, 10**30))

    def test_scales(self):
        for ratio in [r for h, s, r in b.MODES]+[b.NOMINAL]:
            root = b.root(ratio)
            target = ratio*b.SCALE**500
            self.assertLessEqual(root**500, target)
            self.assertGreater((root+1)**500, target)
        for i, (c, s) in enumerate(b.rotations()):
            self.assertAlmostEqual(c/b.SCALE, cos(i*tau/600), places=13)
            self.assertAlmostEqual(s/b.SCALE, sin(i*tau/600), places=13)
        for t, w in [(Q(975), Q(0)), (Q(975), Q('16.001')), (Q('989.69795596'), Q('16.001'))]:
            gains = list(b.gains(t, w))
            self.assertEqual(len(gains), 36000)
            self.assertTrue(all(x >= y for x, y in zip(gains, gains[1:])))
            for i in range(22600, 24200):
                self.assertAlmostEqual(gains[i]/b.SCALE, fixed.gain(i, float(t), float(w)),
                                       places=12)

    def test_invalid_models(self):
        q = (0,)*8
        for model in [(799, 0, q), (990, Q(16), q), (975, 0, q[:-1]),
                      (975, 0, (Q(1, 10**8),)*8), (975, 0, (9000,)*8)]:
            with self.assertRaises(ValueError):
                next(b.waveform(model))
        with self.assertRaises(ValueError):
            b.check((975, 0, q), b.readings(2))

    def test_keeping_dominated_frames(self):
        # Frame 0 is weaker than frame 1 on the initial pairs. It becomes
        # essential when the fourth set arrives. Frame 2 covers the second and third.
        base = [{0, 1}, {1, 2}, {2}]
        columns = m.patterns(base)
        plan, = m.covers(columns, len(base))
        slots = tuple(m.slots(plan, columns))
        self.assertIn({0, 1}, slots)
        self.assertEqual(set(m.narrow(slots, base+[{0}])), {frozenset({0}), frozenset({2})})
        self.assertIsNone(m.narrow(slots, base+[{0}, {1}]))

    def test_all_minimum_covers(self):
        groups = [{0, 1, 3}, {0, 2, 3, 4}, {1, 2}, {4, 5}, {5, 6}]
        for n in range(1, len(groups)+1):
            for base in combinations(groups, n):
                columns = m.patterns(base)
                plans = m.covers(columns, n)
                for k in range(1, 8):
                    hits = [set(c) for c in combinations(range(7), k)
                            if all(g.intersection(c) for g in base)]
                    if hits:
                        break
                self.assertEqual({len(p) for p in plans}, {k})
                for choice in hits:
                    self.assertTrue(any(all(frames & choice for frames in m.slots(p, columns))
                                        for p in plans))

    def test_all_ninety_four_pairs(self):
        pairs = tuple(m.pairs())
        groups = b.supports(pairs)
        self.assertEqual(m.verify(groups), [432, 432, 320, 134, 110, 94, 56, 0])
        self.assertEqual(len(set(m.TRIAL)), 25)
        self.assertFalse(set(m.TRIAL).intersection(fixed.OLD))
        page = Path(m.__file__).with_name('listen.html').read_text(encoding='utf-8')
        data = page.split('const trialFrames = ', 1)[1].split(';', 1)[0]
        self.assertEqual(tuple(json.loads(data)), m.TRIAL)
        # Cross-check all 3,384,000 decisions with the previous floating
        # point implementation. The lower bound uses integer comparisons.
        frames = tuple((i, fixed.free(i)) for i in range(fixed.LENGTH))
        for pair, group in zip(pairs, groups, strict=True):
            models = [(float(t), float(w), tuple(map(float, c))) for t, w, c in pair]
            fixed.check_pair(models)
            self.assertEqual(frozenset(fixed.distinguishing(frames, models)), group)
        step, rise = map(tuple, map(b.waveform, pairs[-1]))
        for schedule, diff, frame in [(m.TRIAL, 13.927031, 23775), (m.FRAMES, 23.808515, 23762)]:
            value, i = max((abs(step[j]-rise[j])/b.COUNT_SCALE, j) for j in schedule)
            self.assertEqual(i, frame)
            self.assertAlmostEqual(value, diff, places=6)


if __name__ == "__main__":
    unittest.main()

# SPDX-License-Identifier: GPL-3.0-only
"""Study 3l. Exercise the online decisions and the continuous band checks."""

from itertools import product
from pathlib import Path
import unittest

import choose_press as p
from joint_press import LENGTH, OLD
from minimum_press import pairs
from press_duration import predict, report


class Choose(unittest.TestCase):
    def test_plans(self):
        self.assertEqual(p.PILOT, (22631, 23831))
        self.assertEqual(sorted(set(p.CUTS)), list(p.CUTS))
        self.assertEqual(len(p.PLANS), len(p.CUTS)+1)
        for j, cut in enumerate(p.CUTS):
            self.assertEqual(p.branch(2300, cut+2530-.001), j)
            self.assertEqual(p.branch(2300, cut+2530), j+1)
        note = Path(p.__file__).parent/"studies"/"03l-choosing.md"
        study = note.read_text(encoding="utf-8")
        for j, (extra, first, second) in enumerate(p.PLANS):
            edge = str(p.CUTS[j-1]).replace("-", "−") if j else "No lower limit"
            self.assertIn(f"| {j+1} | {edge} | {', '.join(map(str, extra))} |", study)
            f = p.frames(j)
            self.assertEqual(len(f), 10)
            self.assertEqual(len(set(f)), 10)
            self.assertFalse(set(f).intersection(OLD))
            self.assertTrue(all(192 <= i < LENGTH-192 for i in f))
            self.assertTrue(first and second)
            for cap, h, w in first+second:
                self.assertEqual(len(w), 10)
                self.assertTrue(any(w))
                self.assertTrue(all(isinstance(v, int) for v in (cap, h, *w)))
        for i in (0, 1, 9):
            with self.assertRaises(ValueError):
                p.ten(iter_read([0]*i+[float("nan")]+[0]*(9-i)))

    def test_continuous_bounds(self):
        self.assertEqual(p.BANDS, ((1.5, 16), (4, 17.5)))
        for test in range(2):
            plans, long = p.check(test)
            self.assertEqual(len(plans), 15)
            self.assertTrue(all(n > 0 for n in [*plans, long]))

    def listen(self, pilot, extra):
        chosen = p.frames(p.branch(*pilot))
        calls = []

        def read(i):
            self.assertEqual(i, chosen[len(calls)])
            calls.append(i)
            return (pilot+extra)[len(calls)-1]

        result = p.ten(read)
        self.assertEqual(tuple(calls), chosen)
        return result

    def test_notes(self):
        for width, answer in zip((0, 10, 20), (8, 9.5, 12)):
            pilot = report(width, p.PILOT)
            self.assertEqual(pilot, (2339, 1880))
            f = p.frames(p.branch(*pilot))
            self.assertEqual(self.listen(pilot, report(width, f[2:])), answer)

    def test_pair_79(self):
        pair = list(pairs())[78]
        for late, plan, peak, gap in ((2078.5, 14, 24035, 19.793), (2079, 15, 226, 52.858)):
            pilot = 2349, late
            self.assertEqual(p.branch(*pilot)+1, plan)
            f = p.frames(plan-1)
            a, b = [predict(f, float(t), float(w), list(map(float, c))) for t, w, c in pair]
            for x in (a, b):
                self.assertTrue(all(abs(r-v) <= 7 for r, v in zip(pilot, x[:2])))
            greatest, where = max((abs(x-y), i) for i, x, y in zip(f, a, b))
            self.assertEqual((where, round(greatest, 3)), (peak, gap))
            for x, y, answer in ((a, b, 8), (b, a, 9.5)):
                extra = tuple(max(v-7, min(v+7, (v+u)/2)) for v, u in zip(x[2:], y[2:]))
                self.assertEqual(self.listen(pilot, extra), answer)

    def test_extreme_errors(self):
        # Each pilot can independently send us to a new set of eight.
        for pair in list(pairs())[::10]:
            for t, width, c in pair:
                model = float(t), float(width), tuple(map(float, c))
                x, y = predict(p.PILOT, *model)
                for a, b in product((-7, 7), repeat=2):
                    pilot = (x+a, y+b)
                    values = predict(p.frames(p.branch(*pilot))[2:], *model)
                    for errors in product((-7, 7), repeat=8):
                        extra = tuple(u+v for u, v in zip(values, errors))
                        self.assertLessEqual(abs(self.listen(pilot, extra)-width), 8)

    def test_all_shared_pilots(self):
        # For each pair, cover every plan reachable with identical pilots.
        plans = set()
        split = switch = 0
        for pair in pairs():
            def predictions(frames):
                return [predict(frames, float(t), float(w), list(map(float, c)))
                        for t, w, c in pair]

            x, y = predictions(p.PILOT)
            if any(abs(a-b) > 14 for a, b in zip(x, y)):
                split += 1
                continue
            low = p.branch(min(x[0], y[0])+7, max(x[1], y[1])-7)
            high = p.branch(max(x[0], y[0])-7, min(x[1], y[1])+7)
            self.assertIn(high-low, (0, 1))
            switch += high > low
            for j in range(low, high+1):
                plans.add(j)
                a, b = predictions(p.frames(j)[2:])
                self.assertGreater(max(abs(u-v) for u, v in zip(a, b)), 14)
        self.assertEqual((split, switch), (7, 11))
        self.assertEqual(plans, set(range(15)))


def iter_read(values):
    data = iter(values)
    return lambda _: next(data)


if __name__ == "__main__":
    unittest.main()

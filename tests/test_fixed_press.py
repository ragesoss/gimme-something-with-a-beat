# SPDX-License-Identifier: GPL-3.0-only
"""Study 3j. Check the rule, the whole-note lower bound and the player."""

from itertools import combinations
import json
from math import cos, sin, tau
from pathlib import Path
import unittest

import fixed_press as p
from phase import PHASES, coefficients


def sample(i, t, w, c):
    """Independently integrate a ramp as a difference of squared hinges."""
    u = i/24-t
    loss = max(0, u)
    if w:
        loss = (max(0, u+w/2)**2-max(0, u-w/2)**2)/(2*w)
    total = 0
    for j, rate in enumerate((.92, .98, .96, .99)):
        angle = tau*(440 if j < 2 else 880)*i/24000
        scale = rate**(i/500)
        if j in (0, 2):
            scale *= (2/3)**(.048*loss)
        total += scale*(cos(angle)*c[2*j]+sin(angle)*c[2*j+1])
    return total


class Fixed(unittest.TestCase):
    def test_schedule(self):
        self.assertEqual(tuple(sorted(set(p.FRAMES))), p.FRAMES)
        self.assertEqual(len(p.FRAMES), 26)
        self.assertFalse(set(p.FRAMES).intersection(p.OLD))
        self.assertTrue(all(192 <= i < p.LENGTH-192 for i in p.FRAMES))
        page = Path(p.__file__).with_name("listen.html").read_text(encoding="utf-8")
        data = page.split("const fixedFrames = ", 1)[1].split(";", 1)[0]
        self.assertEqual(tuple(json.loads(data)), p.FRAMES)
        for w, answer in zip(p.CLIPS, (8, 9.5, 12)):
            self.assertEqual(p.estimate(p.report(w, p.FRAMES)), answer)
        for data in ([0]*25, [0]*27, [0]*25+[float("nan")]):
            with self.assertRaises(ValueError):
                p.estimate(data)

    def test_bands(self):
        left = 0
        for test in p.TESTS:
            short, long, rows = test
            self.assertEqual(long-left, 16)
            self.assertLess(left, short)
            self.assertEqual({i for _, raw in rows for i in raw}, set(p.FRAMES))
            for weights, _ in p.rules(rows):
                self.assertAlmostEqual(sum(abs(k) for _, k in weights), 1)
            self.assertTrue(all(n > 0 for n in p.check(test)))
            left = short
        self.assertEqual(p.FULL-left, 16)

    def test_thresholds(self):
        # Put the worst signed errors on a sum that detects a short press.
        c = coefficients(PHASES)
        for t in (960, 969.22, 973.70457, 978.32, 980.517, 986):
            for short, long, rows in p.TESTS:
                for w in (0, short, long, 20):
                    self.assertLess(p.norm([sample(i, t, w, c)-y
                                            for i, y in zip(p.OLD, p.readings(2))]), 175)
                    x = [sample(i, t, w, c) for i in p.FRAMES]
                    gap, best = max((p.score(r, x)-cap, r) for r, cap in p.rules(rows))
                    self.assertTrue(gap > 14 if w <= short else gap < 0)
                    values = x.copy()
                    for k, a in best:
                        values[k] += (-7 if a > 0 else 7)*(1 if w <= short else -1)
                    self.assertLessEqual(abs(w-p.estimate(values)), 8)

    def test_one_frame_earlier(self):
        moved = (*p.FRAMES[:-1], 24212)
        self.assertEqual(p.FRAMES[-1], 24213)
        pair = next(r for r in p.rivals() if r[0][0] == 980.49701024)
        for frames, gap in ((p.FRAMES, 14.224351565), (moved, 13.997539983)):
            differences = [abs(sample(i, *pair[0])-sample(i, *pair[1])) for i in frames]
            self.assertAlmostEqual(max(differences), gap)

    def test_cover(self):
        # Overlapping sets with repeated and dominated choices.
        groups = [{0, 1, 3}, {0, 2, 3, 4}, {1, 2}, {4, 5}, {5, 6}]
        for size in range(1, len(groups)+1):
            for part in combinations(groups, size):
                best = p.cover(part)
                self.assertTrue(all(g.intersection(best) for g in part))
                for trial in combinations(range(7), len(best)-1):
                    self.assertFalse(all(g.intersection(trial) for g in part))

    def test_whole_note_and_omissions(self):
        groups = tuple(p.supports())
        self.assertEqual(len(groups), 41)
        best = p.cover(groups)
        self.assertEqual(len(best), 25)
        self.assertTrue(all(g.intersection(best) for g in groups))
        seen = set()
        for pair, group in zip(p.rivals(), groups, strict=True):
            for model in pair:
                err = [sample(i, *model)-y for i, y in zip(p.OLD, p.readings(2))]
                self.assertLess(p.norm(err), 175)
            gaps = {i: abs(sample(i, *pair[0])-sample(i, *pair[1])) for i in p.FRAMES}
            selected = {i for i, gap in gaps.items() if gap > 14}
            self.assertTrue(selected)
            self.assertEqual(selected, group.intersection(p.FRAMES))
            if len(selected) == 1:
                seen.update(selected)
                self.assertLess(max(gaps[i] for i in p.FRAMES if i not in selected), 14)
        self.assertEqual(seen, set(p.FRAMES))


if __name__ == "__main__":
    unittest.main()

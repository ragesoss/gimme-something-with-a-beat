# SPDX-License-Identifier: GPL-3.0-only
"""Check the comparison between the two damper experiments."""

import unittest

import bridge_probes as b
import fading as f
from dominance import combine, duals, dot, norm


class BridgeProbes(unittest.TestCase):
    def test_original_states_and_recordings(self):
        self.assertEqual(tuple(b.THREE), (23395, 23177, 23176))
        self.assertEqual(b.QUARTER, (23381, 23395))
        for source, expected in zip(f.PROFILES, ((3537, 2395), (3273, 3262))):
            self.assertEqual(tuple(b.observed(source, b.QUARTER)), expected)
            rms, extra = b.on_beat(source)
            self.assertLess(rms, .29)
            self.assertLess(extra, 1.4)
        self.assertEqual(b.INTERIOR, (-1080, 1320))
        for source in f.PROFILES:
            for rms, extra in b.fits(source, b.INTERIOR, b.WITH_BOTH[source], b.QUARTER):
                self.assertLess(rms, 24.35)
                self.assertLess(extra, 9.901)
        for rms, extra in b.fits(f.COMMON, b.ENDS, b.WITH_FIRST, b.QUARTER[:1]):
            self.assertLess(rms, 22.81)
            self.assertLess(extra, .001)
        for rms, extra in b.fits(f.COMMON, b.ENDS, b.WITH_THREE, tuple(b.THREE)):
            self.assertLess(rms, 23.18)
            self.assertLess(extra, 8.01)

    def test_time_coverage_and_propagation(self):
        for end, limits in zip(b.ENDS, ((900, 945), (1075, 1100))):
            start, stride, count = b.STRIPS[end]
            lo, hi = f.RATE+start, f.RATE+start+stride*count
            self.assertEqual((lo, hi), tuple(24*i for i in limits))
            self.assertTrue(hi < min(b.QUARTER) or lo > max(b.QUARTER))
            for loss in f.PROFILES:
                for gamma in (4, f.Q(27, 4), 12):
                    path = b.trajectory(loss, gamma, end)
                    self.assertEqual(len(path), count)
                    for k in (0, count//2, count-1):
                        u = start+stride*f.Q(2*k+1, 2)
                        direct = (f.prior(loss, f.STRING, gamma, f.PROBE, u),
                                  *(b.probe(loss, gamma, u, i) for i in b.QUARTER))
                        for row, expected in zip(path[k], direct):
                            self.assertLessEqual(max(abs(x-y) for x, y in zip(row, expected)), 1)

    def test_whole_strength_range(self):
        for source in f.PROFILES:
            for profile in f.PROFILES:
                for offset in b.ENDS:
                    self.assertGreater(b.exclude(source, profile, offset), 0)
        with self.assertRaises(ValueError):
            b.exclude(f.COMMON, f.COMMON, 0)

    def test_contact_coordinates(self):
        # Independent QR using states *at* contact for selected strengths.
        for loss in f.PROFILES:
            y = (*f.readings(loss, f.PROBE), *b.observed(loss, b.QUARTER))
            for u in b.ENDS:
                for gamma in (4, 7, 8, 10, 12):
                    def row(frame):
                        t = frame-f.RATE-u
                        if t <= f.HOP:
                            return f.step(loss, f.STRING, gamma if t > 0 else 0, t)[-1]
                        out = f.step(loss, f.STRING, gamma, t%f.HOP)[-1]
                        hop = f.step(loss, f.STRING, gamma, f.HOP)
                        for _ in range(t//f.HOP):
                            out, = f.multiply((out,), hop)
                        return out

                    rows = (row(f.RATE-f.PROBE), *(row(f.RATE+i) for i in f.LATE),
                            *(row(i) for i in b.QUARTER))
                    columns = [tuple(v/f.FIXED for v in col) for col in zip(*rows)]
                    pred = combine(columns, [dot(v, y) for v in duals(columns)])
                    error = norm([a-v for a, v in zip(pred, y)])
                    self.assertGreater(error**2, f.BUDGET2+2*b.NOISE**2)
                    direct = (*b.original(loss, gamma, u),
                              *(b.probe(loss, gamma, u, i) for i in b.QUARTER))
                    lo, hi = f.Observation(direct, direct, 2*f.ROUNDING).bounds(y)
                    self.assertLess(lo, error)
                    self.assertLess(error, hi)


if __name__ == "__main__":
    unittest.main()

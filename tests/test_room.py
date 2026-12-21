# SPDX-License-Identifier: GPL-3.0-only
"""Check the blind calibration, its counterexample and the finite experiment."""

import cmath
from math import pi
import unittest

import bridge
import room


def exact(row):
    return row, (0,)*4


class CalibrationTests(unittest.TestCase):
    def test_different_instruments_same_album(self):
        for w in (0.5, 0.7, 1, 1.6, 2):
            a = room.sensed((1, w, 1))
            b = room.sensed((1, (w+2)/3, 1), room.other_path(), bridge.B)
            for x, y in zip(a, b):
                self.assertLess(abs(x-y), 1e-14)

    def test_many_symmetric_strikes_still_rank_deficient(self):
        rows = [exact(room.sensed((1, w, 1))) for w in (0.5, 1, 2)]
        self.assertTrue(all(abs(x) < 1e-14 for x, _ in room.cofactors(rows)))

    def test_full_rank_calibrates_other_path_and_other_instrument(self):
        for model, gain in ((bridge.A, room.PATH), (bridge.B, room.other_path()),
                            (bridge.A, (0.2j, -3, -1.2j, 0.3+0.7j))):
            hits = ((2, 2, 2), (0.1, 0.2, 0.1), (1, 1, 2), (3, 1, 1))
            rows = [exact(room.sensed(h, gain, model)) for h in hits]
            calibration = room.cofactors(rows[:3])
            scales = [x*g for (x, _), g in zip(calibration, gain)]
            self.assertGreater(abs(scales[0]), 1e-6)
            for scale in scales:
                self.assertLess(abs(scale/scales[0]-1), 1e-12)
            for hit, row in zip(hits, rows):
                lo, hi = room.tau_band(row, calibration)
                self.assertAlmostEqual(lo, model[0]*hit[1]/sum(hit))
                self.assertEqual(lo, hi)
            self.assertLess(room.residual(rows[-1], calibration)[0], 1e-13)

    def test_absent_gain_cannot_be_inverted(self):
        gain = (0, 1, 1, 1)
        rows = [exact(room.sensed(h, gain)) for h in room.HITS[:3]]
        calibration = room.cofactors(rows)
        self.assertTrue(all(x == 0 for x, _ in calibration[1:]))
        self.assertIsNone(room.tau_band(rows[0], calibration))

    def test_lagrange_sign_and_phase(self):
        source = (2+3j, -4j, 1.2, -0.2+0.3j)
        y = [sum((z*cmath.exp(2j*pi*f*k*room.HOP/room.RATE)).real
                 for z, f in zip(source, room.FREQUENCIES)) for k in range(8)]
        estimated, _ = room.extract(y)
        for x, z in zip(source, estimated):
            self.assertLess(abs(x-z), 1e-10)
        with self.assertRaises(ValueError):
            room.analysis_rows(hop=0)


class RecordingTests(unittest.TestCase):
    def setUp(self):
        self.rows = list(room.wav_rows())
        self.weights = room.cofactors(self.rows[:3])

    def test_pcm_enclosures(self):
        self.assertEqual(len(self.rows), 5)
        for i, (values, errors) in enumerate(self.rows):
            expected = room.sensed(room.HITS[min(i, 3)], room.MOVED if i == 4 else room.PATH)
            for z, r, v, f in zip(values, errors, expected, room.FREQUENCIES):
                true = 10000*v*cmath.exp(2j*pi*f*room.START/room.RATE)
                self.assertLess(abs(z-true), r)

    def test_three_strikes_and_two_checks(self):
        self.assertTrue(all(abs(v) > r for v, r in self.weights))
        for row, true in zip(self.rows, (3, 4.5, 2.25, 2.25)):
            lo, hi = room.tau_band(row, self.weights)
            self.assertLess(lo, true)
            self.assertGreater(hi, true)
            self.assertGreater(lo, 1.5)  # Entire B range excluded for R <= 2.
        v, e = room.residual(self.rows[3], self.weights)
        self.assertLess(v, e)
        v, e = room.residual(self.rows[4], self.weights)
        self.assertGreater(v, 16*e)
        # The change is a sign flip. Relative phases modulo pi miss it.
        self.assertEqual(room.possible_offsets(self.rows[4], self.rows[0]), [0])

    def test_bad_spacing_abstains(self):
        rows = list(room.wav_rows(hop=4007))
        calibration = room.cofactors(rows[:3])
        self.assertTrue(all(room.tau_band(row, calibration) is None for row in rows[:3]))
        self.assertTrue(all(abs(v) <= r for v, r in calibration))

    def test_misalignment_can_look_like_a_changed_path(self):
        for k in (-480, 480):
            late = list(room.wav_rows(offset=k))[3]
            v, e = room.residual(late, self.weights)
            self.assertGreater(v, e)
            self.assertEqual(room.possible_offsets(late, self.rows[0]), [k])
            v, e = room.residual(room.align(late, k), self.weights)
            self.assertLess(v, e)


class RingingTests(unittest.TestCase):
    def test_overlap_and_no_new_kick(self):
        separated = []
        for i, (before, after, control) in enumerate(room.ringing_rows()):
            self.assertLess(max(map(abs, before+after+control)), 32767)
            self.assertNotEqual(before, control)  # the old sound advanced in phase
            row = room.increment(before, after, 8*room.HOP)
            separated.append(row)
            no_change = room.increment(before, control, 8*room.HOP)
            self.assertTrue(all(abs(z) <= r for z, r in zip(*no_change)))
            clean = list(room.wav_rows())[i]
            for z, e, c, d in zip(*row, *clean):
                self.assertLess(abs(z-c), e+d)
        calibration = room.cofactors(separated)
        for row, expected in zip(separated, (3, 4.5, 2.25)):
            lo, hi = room.tau_band(row, calibration)
            self.assertLess(lo, expected)
            self.assertGreater(hi, expected)
            self.assertGreater(lo, 1.5)

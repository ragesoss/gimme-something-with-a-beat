# SPDX-License-Identifier: GPL-3.0-only
"""Optional NumPy checks. Run python3 -m unittest discover -s research."""
import unittest

import numpy as np

import slide_transfer as s


class SlideTransfer(unittest.TestCase):
    def test_unchanged_prefix_and_shifted_picks(self):
        profile, times, wave = next(s.generate(s.LATE_EARLY, 1))
        np.testing.assert_array_equal(wave[:, 1:, :119*24],
                                      np.repeat(wave[:, :1, :119*24], 3, axis=1))
        for offsets, expected, rank in ((s.ON_TIME, [32, 32, 0, 0], 12),
                                        (s.THREE, [32]*4, 36)):
            adaptive, fixed, size = s.compare(wave, profile, 120, offsets)
            self.assertEqual(size, rank)
            for predicted in (adaptive, fixed):
                counts, joint = s.tally(predicted, offsets, times)
                self.assertEqual(list(counts.diagonal()), expected)
                self.assertEqual(joint.sum(), 32 if rank == 12 else 128)

    def test_continuous_profile_from_opening_only(self):
        profile, times, wave = next(s.generate(s.BETWEEN, .5, common=1))
        estimates = s.refine(wave[:, 0, s.PILOT], with_reference=True)
        # Tuning and reference coordinates are scaled in units of two cents.
        self.assertLess(np.max(abs(estimates[:, [0, 3]]-np.array(profile)[[0, 3]])), .1)
        for i in (0, 3, 17, 24):
            a, f, _ = s.compare(wave[i:i+1], tuple(estimates[i]), 120, s.FIVE)
            for predicted in (a, f):
                _, joint = s.tally(predicted, s.FIVE, times[i:i+1])
                self.assertEqual(joint.sum(), 4)

    def test_time_score_is_inclusive_and_requires_the_action(self):
        # At -6 samples, a proposal at 0 or -12 is exactly 0.25 ms away.
        counts, joint = s.tally(np.array([0, 4, 8, 1]), s.FIVE, [-6])
        self.assertEqual(list(joint), [1, 1, 1, 0])
        self.assertEqual(counts[3, 1], 1)
        _, joint = s.tally(np.array([0, 1, 5, 9]), s.FIVE, [-6])
        self.assertEqual(list(joint), [1, 0, 1, 1])


if __name__ == '__main__':
    unittest.main()

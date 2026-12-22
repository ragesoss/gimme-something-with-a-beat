# SPDX-License-Identifier: GPL-3.0-only
"""Study 6a. Compare the inverse with every possible forward performance."""

from itertools import product
import unittest

import one_more_bar as bar


class OneMoreBar(unittest.TestCase):
    def test_unknown_delay(self):
        rows = bar.histories()
        self.assertEqual((len(rows), bar.ambiguous(rows)), (35, 21))
        self.assertEqual(rows[6, 1], {(1, 0, 0), (1, 1, 1)})
        self.assertEqual(rows[6, 7], {(0, 0, 1), (1, 1, 0)})
        for delay in bar.BITS:
            groups = [{r[:2] for r in g if r[2] == delay} for g in rows.values()]
            self.assertEqual(sum(map(bool, groups)), 28)
            self.assertEqual(max(map(len, groups)), 1)

    def test_all_triples(self):
        rows = bar.histories("later")
        self.assertEqual((len(rows), bar.ambiguous(rows)), (112, 0))
        for heard in product(bar.BEATS, repeat=3):
            possible = rows.get(heard)
            answer = bar.read(*heard)
            if possible:
                self.assertEqual(possible, {answer})
            else:
                self.assertIsNone(answer)
        self.assertEqual(bar.read(6, 1, 7), (1, 0, 0, 1))
        self.assertEqual(bar.read(6, 1, 2), (1, 1, 1, 1))
        for bad in (0, 8, 1.5, True):
            with self.assertRaises(ValueError):
                bar.read(2, bad, 3)

    def test_controls(self):
        for request, c in (("repeat", 1), ("earlier", 6)):
            rows = bar.histories(request)
            self.assertEqual((len(rows), bar.ambiguous(rows)), (91, 21))
            self.assertEqual(rows[6, 1, c], {(1, 0, 0, 0), (1, 1, 1, 1)})


if __name__ == "__main__":
    unittest.main()

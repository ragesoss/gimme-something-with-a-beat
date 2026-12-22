# SPDX-License-Identifier: GPL-3.0-only
"""Closed intervals, all reachable branches and synthetic regression cases."""

import unittest

from build_probe_example import example
from probe_audit import audit, routes


def tiny():
    # There is uncertainty about which side of zero the pilot will land on.
    # The left plan can distinguish A from B, the right plan cannot.
    return dict(columns=["pilot", "left", "right"], errors=[1, 1, 1],
                pilot=["pilot"], weights=[1], cuts=[0], plans=[["left"], ["right"]],
                cases=[["a", "A", [0, 0, 0]], ["b", "B", [0, 3, 2]]])


class Audit(unittest.TestCase):
    def test_touching_and_thresholds(self):
        d = tiny()
        self.assertEqual(audit(d)["fixed_misses"], [0, 1])
        self.assertEqual(audit(d)["conditional_misses"], 1)
        self.assertEqual(audit(d)["first_conditional_miss"], {"cases": ["a", "b"], "plan": 2})
        d["cases"][0][2][0] = -1
        d["cases"][1][2][0] = 1
        self.assertEqual(list(routes([(-1, 1)], [1], [1], [0])), [1])
        self.assertEqual(audit(d)["multiple_possible_plans"], 0)
        self.assertEqual(audit(d)["conditional_misses"], 1)
        d["cases"][0][2][0] = -2
        self.assertEqual(audit(d)["ambiguous_after_pilots"], 0)
        self.assertEqual(audit(d)["conditional_misses"], 0)

    def test_negative_weight_and_fractional_replies(self):
        self.assertEqual(list(routes([(0, 0), (0, 0)], [1, 1], [-2, 1], [-3, -2, 0, 2, 3])),
                         [1, 2, 3, 4, 5])
        # No integer pilot enters the middle plan. A half unit does.
        self.assertEqual(list(routes([(0, 0)], [1], [2], [1, 2])), [0, 1, 2])

    def test_crossed_and_counted_once(self):
        d = tiny()
        d["cases"] = [["a", "A", [0, 0, 0]], ["b", "B", [0, 5, 5]],
                      ["c", "A", [0, 5, 5]], ["d", "B", [0, 0, 0]]]
        result = audit(d)
        self.assertEqual(result["comparisons"], 4)
        self.assertEqual(result["fixed_misses"], [2, 2])
        self.assertEqual(result["conditional_misses"], 2)

    def test_reject_bad_units_and_plans(self):
        for patch in (dict(errors=[-1, 0, 1]), dict(weights=[0]), dict(cuts=[0.5]),
                      dict(plans=[["left"], ["pilot"]]), dict(plans=[["left"], ["missing"]]),
                      dict(plans=[["left"], ["right", "left"]]), dict(cases=[])):
            with self.assertRaises(ValueError):
                audit(tiny() | patch)

    def test_distributed_study(self):
        data = example()
        result = audit(data)
        self.assertEqual(result["cost"], 8)
        self.assertEqual(result["comparisons"], 94**2)
        self.assertEqual(result["ambiguous_after_pilots"], 648)
        self.assertEqual(result["multiple_possible_plans"], 374)
        self.assertEqual(result["best_fixed_misses"], 166)
        self.assertEqual(result["best_fixed_plans"], [21])
        self.assertEqual(result["conditional_misses"], 0)
        # Squeeze the exact seven-count comparison between two integer tables.
        self.assertEqual(result, audit(data | {"errors": [e-2 for e in data["errors"]]}))
        reverse = audit(data | {"plans": data["plans"][::-1]})
        self.assertEqual(reverse["conditional_misses"], 309)
        noisy = audit(data | {"errors": [8000001]*len(data["columns"])})
        self.assertEqual(noisy["conditional_misses"], 5)
        self.assertEqual(noisy, audit(data | {"errors": [7999999]*len(data["columns"])}))
        self.assertEqual(noisy["first_conditional_miss"], {"cases": ["step-10", "rise-10"], "plan": 8})


if __name__ == "__main__":
    unittest.main()

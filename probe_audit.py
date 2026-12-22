# SPDX-License-Identifier: GPL-3.0-only
"""Compare fixed and conditional choices on a finite list of possible performances.

All predictions, weights, cut points and error limits use integer units. Replies
may be real. Error intervals are closed and may vary independently by column.
See PROBES.md for the format and the limits of the calculation.
"""

import argparse
from bisect import bisect_right
from itertools import combinations
import json
from pathlib import Path


def routes(centres, radii, weights, cuts):
    """All reachable zero-based plans for shared pilot replies, or none."""
    low = high = 0
    for (x, y), error, weight in zip(centres, radii, weights, strict=True):
        lo, hi = max(x, y)-error, min(x, y)+error
        if lo > hi:
            return range(0)
        low += min(weight*lo, weight*hi)
        high += max(weight*lo, weight*hi)
    # Each value in the interval is attainable. An exact cut goes right.
    return range(bisect_right(cuts, low), bisect_right(cuts, high)+1)


def audit(data):
    """Count each unlike-answer pair once per rule, even on several routes."""
    names = data["columns"]
    errors = data["errors"]
    pilot = data["pilot"]
    plans = data["plans"]
    weights, cuts = data["weights"], data["cuts"]
    rows = data["cases"]
    if not all(isinstance(v, list) for v in (names, errors, pilot, plans, weights, cuts, rows)):
        raise ValueError("expected lists")
    if not all(isinstance(n, str) and n for n in names) or len(set(names)) != len(names):
        raise ValueError("give each column a distinct name")
    if any(type(i) is not int for i in errors+weights+cuts):
        raise ValueError("use integer units")
    if len(errors) != len(names) or any(e < 0 for e in errors):
        raise ValueError("give each column a nonnegative error bound")
    if not pilot or len(pilot) != len(weights) or not any(weights):
        raise ValueError("supply a weighted pilot observation")
    if len(plans) != len(cuts)+1 or cuts != sorted(set(cuts)):
        raise ValueError("need one more plan than increasing cuts")
    if not all(isinstance(p, list) and p for p in plans) or len({len(p) for p in plans}) != 1:
        raise ValueError("plans must have the same positive cost")
    index = {n: i for i, n in enumerate(names)}
    for plan in plans:
        f = pilot+plan
        if any(not isinstance(n, str) or n not in index for n in f) or len(set(f)) != len(f):
            raise ValueError("unknown or repeated reading in a schedule")
    seen = set()
    for name, answer, values in rows:
        if not all(isinstance(n, str) and n for n in (name, answer)) or name in seen:
            raise ValueError("give each case a unique name and an answer")
        if not isinstance(values, list) or len(values) != len(names) or any(type(x) is not int for x in values):
            raise ValueError("give each case one integer prediction per column")
        seen.add(name)
    if len({answer for _, answer, _ in rows}) < 2:
        raise ValueError("need at least two different answers")

    start = [index[n] for n in pilot]
    radius = [errors[i] for i in start]
    masks = [sum(1 << index[n] for n in p) for p in plans]
    fixed = [0]*len(plans)
    pairs = shared = switching = misses = 0
    witness = None
    for (a, first, x), (b, second, y) in combinations(rows, 2):
        if first == second:
            continue
        pairs += 1
        possible = routes(((x[i], y[i]) for i in start), radius, weights, cuts)
        if not possible:
            continue
        shared += 1
        switching += len(possible) > 1
        marks = sum(1 << i for i, (v, w, e) in enumerate(zip(x, y, errors, strict=True))
                    if abs(v-w) > 2*e)
        missed = False
        for j, mask in enumerate(masks):
            if marks & mask:
                continue
            fixed[j] += 1
            if j in possible:
                missed = True
                if witness is None:
                    witness = {"cases": [a, b], "plan": j+1}
        misses += missed
    return {"cost": len(pilot)+len(plans[0]), "comparisons": pairs,
            "ambiguous_after_pilots": shared, "multiple_possible_plans": switching,
            "fixed_misses": fixed, "best_fixed_misses": min(fixed),
            "best_fixed_plans": [k+1 for k, count in enumerate(fixed) if count == min(fixed)],
            "conditional_misses": misses, "first_conditional_miss": witness}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(json.loads(args.table.read_text(encoding="utf-8"))), indent=2))

# SPDX-License-Identifier: GPL-3.0-only
"""Precision versus number of bridge readings. See studies/02j-precision.md.

schedule() gives the frames to request in time order. read() takes the
fourteen ordinary counts in Study 2g order and those replies in time order.
Everything below read() checks the examples and certificates.
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import ceil

import calibration as c
import sparse_reads as s
from precision_data import EXTRA, GROUPS, RIVALS, SCORES
from variation import performance

GOALS = ("side", "time", "band")
TRIPLE = ("band", tuple(sorted(s.INDICES)))


def plan(goal, n):
    """Score positions, then extra positions whose readings have zero weight."""
    if goal not in GOALS or not (3 if goal == "band" else 2) <= n <= 14:
        raise ValueError("use side or time with 2–14 readings, or band with 3–14")
    used = max((idx for task, idx in (*SCORES, TRIPLE) if task == goal and len(idx) <= n),
               key=len)
    extra = tuple(i for i in range(14) if i not in used)
    return used, used+extra[:n-len(used)]


def schedule(goal, n):
    """Return n distinct frames in chronological order."""
    return tuple(sorted(c.FRAMES[i] for i in plan(goal, n)[1]))


def read(goal, counts, replies, rms):
    """Return L, E, or None. Necessary tests only. Existence is separate.

    side certifies the side of the beat for the midpoint. time gives the
    narrower Study 2i windows. band gives the Study 2i strengths.
    Supply the second RMS allowance as a fraction, integer or decimal string.
    """
    n = len(replies)
    used, positions = plan(goal, n)
    rms = Q(rms)
    if rms < 0 or len(counts) != 14:
        raise ValueError("supply fourteen ordinary counts and a nonnegative allowance")
    if not c.excludes(c.PROFILE, counts, 25) or not s.excludes(s.CEILING, counts, replies):
        return None
    by_frame = dict(zip(schedule(goal, n), replies))
    if (goal, used) == TRIPLE:
        # Reuse the narrower spread cells already checked in Study 2i.
        def passes(row):
            return s.below(row, s.CUT[row], counts, s.INDICES, replies, rms)

        late = passes(s.LIGHT)
        early = all(map(passes, s.STRONG_ROWS))
    else:
        data = tuple(by_frame[c.FRAMES[i]] for i in positions)
        results = [s.below((w, z), Q(cut, 1000), counts, used, data, rms)
                   for cut, w, z in SCORES[goal, used]]
        half = len(results)//2
        late, early = all(results[:half]), all(results[half:])
    if late and early:
        raise ValueError("incompatible reports")
    return "L" if late else "E" if early else None


def regions(goal, n):
    """One closed region per score. Grid entries are strength x 1000, step."""
    if goal != "band":
        grid = ((4000, 2), (4400, 2), (4800, 2), (5290, 0))
        return ((900, 1000 if goal == "side" else 1030, grid),
                (1000 if goal == "side" else 960, 1100, grid))
    weak = ((4135, 2), (4550, 2), (5290, 0))
    firm = ((4000, 2), (4600, 2), (5035, 0))
    if n in (4, 5):
        return ((900, 1100, weak), (900, 1100, firm))
    fine = (((4135, Q(1, 2)), (4285, 2), (4550, 2), (5290, 0)) if n == 6 else
            ((4135, 1), (4375, 2), (4800, 2), (5290, 0)))
    return ((900, 1050, weak), (1050, 1100, fine),
            (900, 925, firm), (925, 1100, firm))


def certify():
    """Check the new score cuts. The three inherited checks live in 2g and 2i."""
    for (goal, idx), rows in SCORES.items():
        cells = regions(goal, len(idx))
        for (cut, w, z), (start, stop, grid) in zip(rows, cells, strict=True):
            if len(z) != len(idx) or plan(goal, len(idx))[0] != idx:
                raise ValueError("check schedule and weights")
            for (a, step), (b, _) in zip(grid, grid[1:]):
                if c.lower(1, w, start, stop, a, b, step) <= Q(cut, 1000):
                    raise ValueError(f"failed cut for {goal} {idx} at {a}, {start}")
    return len(SCORES)


@lru_cache(None)
def ideal(slot):
    """Positive for E, negative for L, counting slots from one."""
    return c.predictions(performance(abs(slot), slot > 0), c.PAIR)


@lru_cache(None)
def report(slot, moving=False):
    values = tuple(Q(x, c.FIXED) for x in ideal(slot))
    return values if moving else tuple(map(round, values))


def tolerance(goal, n, *, moving=False):
    """Certified RMS in hundredths (fixed answers) or thousandths (any answers)."""
    positions = [c.FRAMES.index(f) for f in schedule(goal, n)]
    trials = [(tuple(report(slot, moving)[i] for i in positions), "E" if slot > 0 else "L")
              for j in range(1, 21) for slot in (-j, j)]

    def works(amount):
        # From ideal to reply to rival, plus 0.001 for propagation.
        rms = Q(2*amount+1, 1000) if moving else Q(amount, 100)
        return all(read(goal, c.TARGET, y, rms) == kind for y, kind in trials)

    scale = 1000 if moving else 100
    lo, hi = scale//2, 50*scale  # rounding costs at most half a count
    if not works(lo) or works(hi):
        raise ValueError("check search range")
    while hi-lo > 1:
        mid = (lo+hi)//2
        if works(mid):
            lo = mid
        else:
            hi = mid
    return lo


def competitors(goal, moving=False):
    """Yield verified alternative predictions in fixed point."""
    extra = EXTRA if moving and goal == "band" else ()
    for slot, g, t, d, rise, *h in RIVALS[goal]+extra:
        ms, gamma = Q(t, 10000), Q(g, 10**6)
        case = ms, gamma, Q(d, 10**8), tuple(Q(x, 1000) for x in h), bool(rise)
        if goal == "side":
            outside = ms == 1000
        elif goal == "time":
            outside = ms >= 960 if slot > 0 else ms <= 1030
        else:
            outside = gamma <= s.FIRM[0] if slot > 0 else gamma >= s.WEAK[1]
        if not outside or c.error(case, c.TARGET) >= 25:
            raise ValueError("invalid alternative")
        yield slot, c.predictions(case, c.PAIR)


def costs(predictions, answers):
    """Squared costs for all subsets in mask order, in fixed point."""
    sums = [0]
    for x, y in zip(predictions, answers):
        e = (x-c.FIXED*y)**2
        sums += [v+e for v in sums]
    return sums


def ceilings(goal, omit=(), *, moving=False):
    """Failure thresholds in the same units as tolerance().

    Entry n-1 is for n readings. Optionally omit one specified set of frames.
    """
    skip = sum(1 << c.FRAMES.index(f) for f in omit)
    best = None
    for slot, rival in competitors(goal, moving):
        if moving:
            true = ideal(slot)
            shared = tuple(round(Q(x+y, 2*c.FIXED)) for x, y in zip(true, rival))
            sums = list(map(max, costs(true, shared), costs(rival, shared)))
        else:
            sums = costs(rival, report(slot))
        best = sums if best is None else list(map(min, best, sums))
    largest = [0]*14
    for mask, cost in enumerate(best):
        if mask and mask != skip:
            k = mask.bit_count()-1
            largest[k] = max(largest[k], cost)
    # Use the same propagation allowance as the ordinary report.
    scale = 1000 if moving else 100
    return tuple(ceil(scale*c.rms_bound(cost, k+1)) for k, cost in enumerate(largest))


def surrounds(vectors, i, j):
    """Is the origin strictly inside a triangle of projected residuals?"""
    # Allow 0.001 count per prediction, including the unrounded target.
    e = (2*c.FIXED+999)//1000

    def sign(a, b):
        cross = a[i]*b[j]-a[j]*b[i]
        pad = e*(abs(a[i])+abs(a[j])+abs(b[i])+abs(b[j]))+2*e*e
        return 1 if cross > pad else -1 if cross < -pad else 0

    for a, b, d in combinations(vectors, 3):
        ab = sign(a, b)
        if ab and ab == sign(b, d) == sign(d, a):
            return True
    return False


def perfect_pairs(rounded=False):
    """Check the two-reading obstruction even with zero measurement error."""
    target = (tuple(y*c.FIXED for y in report(-11)) if rounded
              else c.predictions(c.SOFT[1], c.PAIR))
    left = set(combinations(range(14), 2))
    for g, ms, d, hits in GROUPS:
        vectors = []
        for h in hits:
            case = ms, Q(g, 100), Q(d, 1000), tuple(Q(x, 100) for x in h), False
            if case[1] <= s.WEAK[1] or c.error(case, c.TARGET) >= 25:
                raise ValueError("check the competing strike")
            vectors.append(tuple(x-y for x, y in zip(c.predictions(case, c.PAIR), target)))
        left = {(i, j) for i, j in left if not surrounds(vectors, i, j)}
    return left


if __name__ == "__main__":
    for moving in (False, True):
        print("Any answers in thousandths" if moving else "Rounded answers in hundredths")
        for task in GOALS:
            print(task, "ceilings", ceilings(task, moving=moving))
            for n in range(3 if task == "band" else 2, 15):
                print(n, tolerance(task, n, moving=moving), schedule(task, n))
    print("Other schedules", ceilings("side", schedule("side", 3)))
    print("Uncovered pairs", perfect_pairs(), perfect_pairs(True), flush=True)
    print("New schedules checked", certify())

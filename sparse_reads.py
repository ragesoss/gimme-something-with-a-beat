# SPDX-License-Identifier: GPL-3.0-only
"""Spend two or three precise readings on a disputed press. Study 2i.

Call read() with the ordinary observations in Study 2g order and the new
counts in chronological order. The rest of this file verifies the tests
and gives counterexamples for smaller numbers of readings.
"""

from fractions import Fraction as Q
from functools import lru_cache
import json
from pathlib import Path

import before
import calibration as c
from transfer import dot
from variation import FIRM, WEAK, inspect, performance

LENGTH = 60000
BLOCK = 240
INDICES = (12, 2, 10)
FRAMES = tuple(c.FRAMES[i] for i in INDICES)
WINDOW = (900, 1100)
ALL = (4, 12)

# Each score stores its weights on the underlying 14 predictions, then the
# portion assigned to the clean observations. Divide both rows by 10**6.
CEILING = ((-243449, -58212, 362358, -20458, -182740, 75894, -80342,
            -42393, 344625, -46849, -620428, 115219, 484939, 62316), ())
LATE = ((246063, -65487, 745773, 3159, -61290, 8010, 138009,
         62620, -35883, -92079, -42641, 13630, 581296, -50142), (795451, 898250))
EARLY = ((-153860, 66485, -778141, 21683, 25170, -68045, -99542,
          -284, 48254, 69135, 5004, -25278, -570109, 134032), (-715259, -892530))
LIGHT = ((1369, -10499, 576160, 7343, 19027, -483, -11775,
          -1085, -3556, -2625, -574359, 5648, 580790, 10715), (602344, 592631, -592697))
LONG = ((-26296, 72746, -662091, -22358, -62742, -35006, 21966,
         22732, 32692, 27968, 596458, -40637, -435254, -16755), (-555211, -734408, 678680))
SHORT = ((-5250, 73740, -628192, -33581, -97322, -24343, 64663,
          24341, 11700, 20109, 654684, -42091, -387498, -53525), (-524789, -707481, 743274))
LOW = ((-11178, 65595, -564449, -24434, -79835, -25635, 28407,
        17301, 37291, 24811, 733173, -34591, -351067, -65134), (-490865, -650453, 825862))
MIDDLE = ((-22644, 73852, -647084, -30269, -94597, -26791, 50422,
           22072, 26755, 23107, 630784, -38854, -398888, -44083), (-550377, -739578, 734412))
HIGH = ((-34379, 80144, -716581, -38419, -125745, -24395, 82823,
         27075, 19002, 17944, 520187, -41025, -423816, -29144), (-590778, -827948, 648998))
CUT = {CEILING: 7, LATE: Q("77.2"), EARLY: 27, LIGHT: 1014, LONG: 2, SHORT: 3,
       LOW: Q("1.7"), MIDDLE: Q("1.25"), HIGH: 0}
STRONG_ROWS = (LONG, SHORT, LOW, MIDDLE, HIGH)


def split(row, indices=INDICES):
    """Recover the weights on the two separate reports."""
    combined, clean = row
    ordinary = list(combined)
    for i, b in zip(indices, clean):
        ordinary[i] -= b
    return ordinary, clean


def excludes(row, counts, clean):
    return below(row, CUT[row], counts, INDICES, clean, 5)


def below(row, cut, counts, indices, clean, rms):
    """Split weights for readings repeated from the first report."""
    w, b = split(row, indices)
    return short_of(w, b, cut, counts, clean, rms)


def short_of(w, b, cut, counts, clean, rms):
    """Compare the score gap with the sum of two error radii by squaring twice."""
    gap = cut*c.UNIT-dot(w, counts)-dot(b, clean)
    x = len(counts)*25**2*dot(w, w)
    # Even a score using fewer readings pays for the entire budget.
    y = len(clean)*rms**2*dot(b, b)
    excess = gap*gap-x-y
    return gap > 0 and excess > 0 and excess*excess > 4*x*y


def read(counts, clean):
    """Outer bounds on midpoint (ms) and strength (/s). Tightened ends are strict.

    The 14 ordinary counts have 25 counts RMS error. Use the first two or
    all three FRAMES at 5 counts RMS on the same motion. As in Study 2g,
    existence of a fit needs a separate check.
    """
    if len(counts) != 14 or len(clean) not in (2, 3):
        raise ValueError("supply fourteen ordinary counts and two or three cleaner ones")
    if not c.excludes(c.PROFILE, counts, 25) or not excludes(CEILING, counts, clean):
        return WINDOW, ALL
    late = excludes(LATE, counts, clean)
    early = excludes(EARLY, counts, clean)
    time = (1030, 1100) if late else (900, 960) if early else WINDOW
    light = len(clean) == 3 and excludes(LIGHT, counts, clean)
    strong = len(clean) == 3 and all(excludes(w, counts, clean) for w in STRONG_ROWS)
    if (late and early) or (light and strong):
        raise ValueError("incompatible reports")
    strength = WEAK if light else FIRM if strong else (4, FIRM[1])
    return time, strength


def boxes():
    """Row, midpoint limits, spread deviations and strength grid, as in Study 2h.

    Strengths and spread deviations are in thousandths. The step following
    a strength is the spacing in frames of time nodes up to the next strength.
    """
    full = (-4, 4)
    yield CEILING, 900, 1100, full, ((5290, 2), (6000, 4), (7500, 5), (9500, 5), (12000, 0))
    timing = ((4000, 2), (4400, 2), (4800, 2), (5290, 0))
    yield LATE, 900, 1030, full, timing
    yield EARLY, 960, 1100, full, timing
    yield LIGHT, 900, 1100, full, ((4135, 2), (4550, 4), (5290, 0))
    yield LONG, 910, 1100, full, ((4000, 4), (4600, 2), (5035, 0))
    yield SHORT, 900, 910, full, ((4000, 4), (4600, 2), (4980, 0))
    yield LOW, 900, 910, (-4, 1), ((4980, 1), (5035, 0))
    yield MIDDLE, 900, 910, (1, 2), ((4980, Q(1, 2)), (5035, 0))
    yield HIGH, 900, 910, (2, 4), ((4980, 1), (5035, 0))


def certify():
    """The ordinary PROFILE cut for other instruments is checked in calibration.py."""
    results = {}
    for row, start, stop, (left, right), grid in boxes():
        offsets = tuple(Q(3*left+j*(right-left), 3000) for j in range(4))
        least = min(c.lower(1, row[0], start, stop, a, b, step, offsets=offsets)
                    for (a, step), (b, _) in zip(grid, grid[1:]))
        if least <= CUT[row]:
            raise ValueError(f"insufficient margin at {start}, {stop}, {left}, {right}")
        results[row] = least
    return results


# A single perfect reading. Each line gives a pair of possible earlier
# presses at 999 ms with common strength and tuning. Strength and kicks
# in hundredths, spread deviation in thousandths.
BRACKETS = (
    (450, 0, (1022868, 1009445, 1000000), (1000000, 1011248, 1039005)),
    (430, 0, (1000000, 1001103, 1000000), (1000000, 1002097, 1022628)),
    (430, -2, (1003295, 1014014, 1012618), (1000000, 1001220, 1012371)),
    (432, 2, (1010752, 1011838, 1019147), (1000000, 1000854, 1008612)),
    (450, 0, (1000000, 1000000, 1000000), (1000000, 1000000, 1027152)),
    (420, 0, (1011130, 1009506, 1004644), (1000000, 1003571, 1013866)),
    (435, 0, (1007895, 1002560, 1022193), (1000000, 1011962, 1003497)),
    (440, 0, (1014473, 1002398, 1014604), (1000000, 1012175, 1004208)),
)


def brackets():
    for strength, deviation, a, b in BRACKETS:
        yield tuple((999, Q(strength, 100), Q(deviation, 1000),
                     tuple(Q(x, 100) for x in hit), False) for hit in (a, b))


def single():
    """Count uncovered frames after each pair, with 0.0001 count of slack."""
    left = set(range(1, LENGTH))  # frame zero is always zero
    exact = list(trace(c.SOFT[1]))
    for pair in brackets():
        if any(c.error(case, c.TARGET) >= 25 for case in pair):
            raise ValueError("witness misses ordinary readings")
        a, b = map(trace, pair)
        pad = c.FIXED//10000
        for i, (x, y) in enumerate(zip(a, b)):
            if min(x, y)+pad <= exact[i] <= max(x, y)-pad:
                left.discard(i)
        yield len(left)


@lru_cache(maxsize=24)
def sensor(offset, strength):
    """Reuse 240 successive bridge readouts throughout a constant segment."""
    step = before.flow(1, offset, strength, 1)
    return tuple(row for (row,) in before.successive(
        (before.IDENTITY[-1],), step, BLOCK))


def trace(case):
    """All unrounded bridge velocities in fixed point, for the step examples."""
    ms, gamma, offset, hit, rise = case
    if rise or not isinstance(ms, int):
        raise ValueError("use a step at a whole number of milliseconds")
    state = tuple(int(c.FIXED*x) for x in (0, 0, 0, 0, *hit, 0))
    for strength, length in ((0, 24*ms), (gamma, LENGTH-24*ms)):
        rows = sensor(offset, strength)
        for start in range(0, length, BLOCK):
            n = min(BLOCK, length-start)
            for row in rows[:n]:
                yield dot(row, state)//c.FIXED
            stride = before.flow(1, offset, strength, n)
            state = tuple(dot(row, state)//c.FIXED for row in stride)


def rivals():
    """Use the same numerical examples as the offline listening page."""
    text = Path(__file__).with_name("sparse_fits.js").read_text(encoding="utf-8")
    data = text.partition("const bridgeRivals = ")[2].strip().removesuffix(";")
    for ms, offset, *kicks in json.loads(data):
        yield ms, Q("4.14"), Q(offset, 1000), tuple(Q(x, 100) for x in kicks), False


def cover_pairs():
    """Require a common rival for every ordered pair, including repeats."""
    target = list(trace(c.SOFT[1]))
    masks = []
    for case in rivals():
        if c.error(case, c.TARGET) >= 25:
            raise ValueError("rival misses ordinary counts")
        # Leave 0.01 count for numerical error and half a count for rounding.
        mask = bytes(abs(x-y)*100 < 449*c.FIXED for x, y in zip(trace(case), target))
        bits = int("".join("1" if hit else "0" for hit in mask), 2)
        masks.append((mask, bits))
    full = (1 << LENGTH)-1
    for i in range(LENGTH):
        covered = 0
        for mask, bits in masks:
            if mask[i]:
                covered |= bits
                if covered == full:
                    break
        else:
            raise ValueError(f"missing a second frame after {i}")
    return LENGTH**2


if __name__ == "__main__":
    for firm in (False, True):
        for n in (2, 3):
            data = [inspect(performance(i, firm)) for i in range(1, 21)]
            answers = {read(c.TARGET, tuple(y[k] for k in INDICES[:n])) for y in data}
            print("E" if firm else "L", n, "clean readings", answers)
    print("Number of ordered frame pairs covered", cover_pairs(), flush=True)
    print("Single frames left", list(single()), flush=True)
    for row, least in certify().items():
        print("Cut", float(CUT[row]), "lower bound (rounded)", round(float(least), 5))

# SPDX-License-Identifier: GPL-3.0-only
"""Variation among recorded presses and a random check of an album.

See studies/02h-variation.md. The score checks are deterministic. Only the
choice of which notes to inspect in the last experiment is random.
"""

from fractions import Fraction as Q
from math import comb

import calibration as c

# Weights on the same fourteen readings, scaled by 10**6 as in calibration.py.
CAP = (-143627, -41961, 576612, 100061, -332088, -94911, -206106, 34401, 462299,
       1425, -507104, 27296, 20237, 11484)
LOW = (-82427, -67092, 425826, 74664, -261109, -22956, -46085, -8745, 303458,
       -21911, -518519, 158466, 579466, 92603)
HIGH = (260209, 41152, -373503, 12910, 192911, -94176, 50964, 41193, -304005,
        34174, 610130, -128771, -507979, -8873)
TOP = (-232706, -62540, 95481, 17659, 74731, -10210, -273705, 2978, 506758,
       -69195, -684566, 73432, 90127, 328875)
CUT = {CAP: Q("-10606.2"), LOW: Q("67.6"), HIGH: 8, TOP: 4}
WEAK = (4, Q("4.135"))
FIRM = (Q("5.035"), Q("5.29"))


def checks():
    """Strengths in thousandths per second. Each cell covers all press times."""
    tail = ((7000, 5), (9500, 5), (12000, 0))
    yield 1, CAP, 900, 1100, ((5250, 1), (5500, 4))+tail
    yield 1, LOW, 900, 1100, ((4135, 2), (4550, 4), (5600, 5), (7300, 5),
                               (9500, 5), (12000, 0))
    yield 1, HIGH, 900, 1100, ((4000, 4), (4600, 2), (5035, 0))
    yield 1, TOP, 900, 1100, ((5290, 2), (5700, 4))+tail


def enclose(counts, rms=5):
    """Necessary bounds only. Each tightened end is strict."""
    lo, hi = c.learn(counts, rms)
    if not c.excludes(c.PROFILE, counts, rms):
        return lo, hi
    for row, ceiling in ((CAP, Q("5.25")), (LOW, WEAK[1]), (TOP, FIRM[1])):
        if c.excludes(row, counts, rms, cut=CUT[row]):
            hi = min(hi, ceiling)
    if c.excludes(HIGH, counts, rms, cut=CUT[HIGH]):
        lo = max(lo, FIRM[0])
    if lo >= hi:
        raise ValueError("no compatible strength")
    return lo, hi


def spread(intervals):
    """Exact extrema of max minus min for the closed interval summaries."""
    intervals = tuple(intervals)
    if not intervals or any(a > b for a, b in intervals):
        raise ValueError("need one or more nonempty intervals")
    lo, hi = zip(*intervals)
    least = max(0, max(lo)-min(hi))
    # Distinct notes must supply the two extremes if they differ.
    most = max((b-a for i, b in enumerate(hi) for j, a in enumerate(lo) if i != j),
               default=0)
    return least, most


def common_band(intervals):
    """A single band certified for the entire inspected set, or no decision."""
    intervals = tuple(intervals)
    if not intervals:
        raise ValueError("no inspected notes")
    for left, right in (WEAK, FIRM):
        if all(left <= a <= b <= right for a, b in intervals):
            return left, right
    return None


def false_claim(total, inspected, exceptions):
    """Bound the chance of issuing a false claim of at most this many exceptions.

    Inspect a uniform subset of a fixed album. Issue the claim only if
    common_band succeeds. This is an unconditional probability.
    """
    if not 1 <= inspected <= total or not 0 <= exceptions < total:
        raise ValueError("check population, sample size and exception allowance")
    # The bands are disjoint. A false claim needs at least exceptions+1
    # outsiders. Fill the largest eligible band, then the other (see study).
    cap = total-exceptions-1
    return Q(comb(cap, inspected)+comb(min(cap, total-cap), inspected),
             comb(total, inspected))


def checks_needed(total, exceptions, risk=Q(1, 20)):
    """First sample size attaining the specified unconditional risk bound."""
    if total < 1 or not 0 <= risk <= 1:
        raise ValueError("check population and risk")
    return next(n for n in range(1, total+1) if false_claim(total, n, exceptions) <= risk)


# Two ways to fit the original references near opposite extremes of variation.
CLOSE = tuple(album[0] for album in c.DRIFT)
FAR = (c.SOFT[0], (Q("1092.625"), Q("5.247"), Q("-.000125"), (18000,)*3, False))


def performance(slot, firm):
    """One of forty performances giving the same coarse report. Slots 1–20."""
    if slot not in range(1, 21):
        raise ValueError("choose a slot in 1–20")
    ms, gamma, tuning, (x, y, z), rise = (c.FIRM if firm else c.SOFT)[1]
    shift = slot-11
    return ms, gamma, tuning, (x+shift*firm, y, z+2*shift), rise


def inspect(case):
    """The cleaner report uses the same time points on the same performance."""
    return tuple(round(Q(v, c.FIXED)) for v in c.predictions(case, c.PAIR))


if __name__ == "__main__":
    refs = [enclose(y) for y in (c.WEAK, c.STRONG)]
    print("Reference intervals", [tuple(map(float, r)) for r in refs])
    print("Strength difference between", *map(float, spread(refs)))
    for pair in (CLOSE, FAR):
        print("Witness", float(pair[1][1]-pair[0][1]), "RMS below",
              *(float(c.error(h, y)) for h, y in zip(pair, (c.WEAK, c.STRONG))))
    for firm in (False, True):
        cases = [performance(i, firm) for i in range(1, 21)]
        band = common_band(enclose(inspect(case)) for case in cases)
        print("Band", tuple(map(float, band)), "coarse RMS below",
              float(max(c.error(case, c.TARGET) for case in cases)),
              "midpoint enclosure", c.locate(c.TARGET, band))
    for n, k in ((11, 2), (12, 2), (19, 0)):
        print("Inspect", n, "allow", k, "false claim at most", false_claim(20, n, k))
    for (_, w), minimum in c.verify(checks(), CUT).items():
        print("Cut", float(CUT[w]), "lower bound (rounded)", round(float(minimum), 4))

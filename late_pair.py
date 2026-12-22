# SPDX-License-Identifier: GPL-3.0-only
"""Two readings anywhere in the note. See studies/02k-late-pair.md.

read() returns a damping range and midpoint bounds, given the fourteen
ordinary readings and a pair of new bridge velocities. The remaining
functions check continuous exclusions and construct exact counterexamples.
"""

from fractions import Fraction as Q
import json
from pathlib import Path

import before
import calibration as c
import sparse_reads as s
from variation import FIRM, WEAK, performance

FIRST = 31667
SECOND = 59785

# Each cut is in thousandths. The row gives fourteen ordinary weights and
# two weights on the extra frames, in millionths. In each pair of rows the
# first excludes gamma >= 4.135 and the second excludes gamma <= 5.035.
BANDS = {
    59784: (
        (122786, (90941, 24795, -92190, -5574, 29916, -21165, 22488, 22764, -35313,
                  3873, 42921, -29659, -26647, -21584, 557486, 815026)),
        (25125, (-76877, -19515, 87098, 4271, -35327, 17787, -9820, -21687, 17548,
                 1808, -23069, 23738, 35470, 28053, -580509, -802204))),
    59785: (
        (241717, (69351, 14061, -56266, 981, 22349, -15095, 10858, 9260, -38953,
                  9437, 66201, -18878, -5077, -37382, 540390, 831327)),
        (28566, (-54699, -10744, 49324, -2763, -28446, 14337, 8440, -9668, 11492,
                 -5133, -38372, 14424, 17064, 46237, -584971, -804247))),
    59786: (
        (218904, (62184, 3342, -36124, 11753, 25436, -15077, -6733, -1364, -47370,
                  17326, 111727, -11842, -11042, -56022, 546332, 822710)),
        (31533, (-43240, -214, 28239, -12871, -30081, 14324, 23212, -890, 18973,
                 -10367, -76547, 6757, 19733, 64267, -586819, -800168))),
}
# Only after the corresponding strength exclusion, at the central frame.
LATE = (9473, (134765, 11640, -93813, 10553, 27112, -25529, 37776, 11464,
               -114048, 18548, 200104, -31139, -66098, -77587, 574354, 758427))
EARLY = (10319, (-87132, -25, 88076, 8683, -30457, -15338, -50790, 8350,
                 119350, -2253, -171863, 15235, 45005, 121016, -609756, -740454))


def read(counts, pair, rms=0, *, second=SECOND):
    """Necessary bounds on strength (/s), then midpoint (ms). Existence is separate.

    Counts in Study 2g order have 25 counts RMS allowance. The two replies
    at FIRST and second share rms, including rounding. Use integers, decimal
    strings or fractions. Tightened endpoints are strict.
    """
    rms = Q(rms)
    if len(counts) != 14 or len(pair) != 2 or second not in BANDS or rms < 0:
        raise ValueError("check report lengths, frame and error allowance")
    counts = tuple(map(Q, counts))
    pair = tuple(map(Q, pair))

    def excludes(row):
        cut, weights = row
        return s.short_of(weights[:14], weights[14:], Q(cut, 1000), counts, pair, rms)

    if not c.excludes(c.PROFILE, counts, 25) or not s.excludes(s.CEILING, counts, pair):
        return s.ALL, s.WINDOW
    weak, firm = map(excludes, BANDS[second])
    if weak and firm:
        raise ValueError("incompatible reports")
    band = WEAK if weak else FIRM if firm else (4, FIRM[1])
    if second == SECOND:
        if weak and excludes(LATE):
            return band, (1030, 1100)
        if firm and excludes(EARLY):
            return band, (900, 960)
    return band, c.locate(counts, band)


def boxes():
    """Second frame, row, midpoint bounds, strength nodes and time steps."""
    for second, (weak, firm) in BANDS.items():
        yield second, weak, 900, 1100, ((4135, 1), (4380, 2), (4800, 2), (5290, 0))
        yield second, firm, 900, 1100, ((4000, 2), (4400, 2), (4800, 1), (5035, 0))
    yield SECOND, LATE, 900, 1030, ((4000, 1), (4135, 0))
    yield SECOND, EARLY, 960, 1100, ((5035, 1), (5290, 0))


def certify():
    """Also run the inherited PROFILE, CEILING and timing checks in 2g and 2i."""
    bounds = {}
    for second, (cut, weights), start, stop, grid in boxes():
        for (a, step), (b, _) in zip(grid, grid[1:]):
            # Split one-frame grids so no path exceeds 2400 increments.
            spans = (start, (start+stop)//2, stop) if step == 1 else (start, stop)
            least = min(c.lower(1, weights, l, r, a, b, step, extra=(FIRST, second))
                        for l, r in zip(spans, spans[1:]))
            if least <= Q(cut, 1000):
                raise ValueError(f"failed cut {cut} for frame {second} at strength {a}")
            bounds[cut] = min(least, bounds.get(cut, least))
    return bounds


def observations(case, frames=(FIRST, SECOND)):
    """Use the ordinary frames as intermediate steps in the fixed-point flow."""
    times = sorted(set(c.FRAMES).union(frames))
    values = dict(zip(times, before.trajectory(case, times)))
    return tuple(Q(values[f], c.FIXED) for f in frames)


# A step just outside the weak band and a common integer pair with slot 20 L.
SHARED = (-3053, 1561)
OTHER = (Q('1027.19956'), Q('4.1351'), Q('-.0000657572'),
         (10000, Q('10092.658947'), Q('10111.643911')), False)


def strikes():
    """Each pair of strikes has a common tuning, midpoint and strength."""
    text = Path(__file__).with_name("late_strikes.js").read_text(encoding="utf-8")
    data = text.partition("const lateStrikes = ")[2].strip().removesuffix(";")
    for ms, deviation, left, right in json.loads(data):
        yield tuple((ms, WEAK[1], Q(deviation, 10**6), tuple(Q(x, 10**6) for x in hit), False)
                    for hit in (left, right))


def check_first(case, target):
    """Bracket an exact match by nudging the low string up or down."""
    ms, g, d, (x, y, z), rise = case
    delta = Q(2, 100000)
    for sign in (-1, 1):
        end = ms, g, d, (x+sign*delta, y, z), rise
        if c.error(end, c.TARGET) >= 25:
            raise ValueError("strike misses the ordinary report")
        # The low string's coefficient at FIRST is negative for these fits.
        if sign*(target-observations(end, (FIRST,))[0]) <= Q(2, 10**6):
            raise ValueError("no strict bracket at first frame")


def unresolved():
    """Second frames where this list fails to exhibit an exact rival for note 2.

    Frame zero and a repeat of FIRST add no constraint. Use the contraction
    bound for the small correction to each strike made by check_first().
    """
    target = list(s.trace(c.SOFT[1]))
    remaining = set(range(1, s.LENGTH))-{FIRST}
    pad = 25*c.FIXED//10**6
    for left, right in strikes():
        for case in (left, right):
            check_first(case, Q(target[FIRST], c.FIXED))
        for i, (x, y) in enumerate(zip(s.trace(left), s.trace(right))):
            if min(x, y)+pad < target[i] < max(x, y)-pad:
                remaining.discard(i)
    return remaining


if __name__ == "__main__":
    for second in BANDS:
        for firm in (False, True):
            pairs = [observations(performance(j, firm), (FIRST, second)) for j in range(1, 21)]
            print(second, "E" if firm else "L", "near-exact enclosures",
                  {read(c.TARGET, p, "0.000001", second=second) for p in pairs})
    left = unresolved()
    print("Remaining frames", len(left), "from", min(left), "through", max(left), flush=True)
    for cut, least in certify().items():
        print("Cut", cut/1000, "lower bound", round(float(least), 6))

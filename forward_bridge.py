# SPDX-License-Identifier: GPL-3.0-only
"""When waiting for the first reply cannot help. See Study 2m.

read() uses a fixed pair in time order. certify() checks its strength
exclusions and limits the first errors at which this pair can fail.
forward_rivals.py checks the counterexamples for the other choices.
"""

from fractions import Fraction as Q
from itertools import combinations
import json
from pathlib import Path

import calibration as c
from late_pair import observations
import sparse_reads as s
from variation import WEAK, FIRM, performance

FIRST, LAST = FRAMES = (32159, 59977)
LOW, HIGH = Q("1.019"), Q("1.020")
START, STOP = Q(".70"), Q(".96")
ROWS = json.loads(Path(__file__).with_name("forward_scores.json").read_text(encoding="utf-8"))


def excludes(row, counts, pair, rms):
    weights, cut = row[-2:]
    return s.short_of(weights[:14], weights[14:], Q(cut, c.UNIT), counts, pair, rms)


def read(counts, pair, rms=LOW):
    """Necessary damping bounds or None, with 25 counts RMS on the old report.

    Supply the new velocities at FRAMES in order. Use integers, decimal
    strings or fractions. The shared RMS allowance includes rounding.
    """
    counts, pair, rms = tuple(map(Q, counts)), tuple(map(Q, pair)), Q(rms)
    if len(counts) != 14 or len(pair) != 2 or rms < 0:
        raise ValueError("check report lengths and error allowance")
    if not c.excludes(c.PROFILE, counts, 25) or not s.excludes(s.CEILING, counts, pair):
        return None
    for family, band in enumerate((WEAK, FIRM)):
        if all(excludes(row, counts, pair, rms) for row in ROWS if row[0] == family):
            return band
    return None


def coverage():
    """Closed boxes inside each target, disjoint interiors and equal volume."""
    for family, (lo, hi) in enumerate(((1000*WEAK[1], 1000*FIRM[1]),
                                      (1000*WEAK[0], 1000*FIRM[0]))):
        target = ((900, 1100), (-4000, 4000), (lo, hi))
        boxes = []
        volume = 0
        for group, l, r, d, e, a, b, *_ in ROWS:
            if group != family:
                continue
            box = ((l, r), (d, e), (a, b))
            if not all(x <= u < v <= y for (u, v), (x, y) in zip(box, target)):
                raise ValueError("outside target")
            volume += (r-l)*(e-d)*(b-a)
            boxes.append(box)
        if volume != 200*8000*(hi-lo):
            raise ValueError("wrong volume")
        for left, right in combinations(boxes, 2):
            if all(x < v and u < y for (x, y), (u, v) in zip(left, right)):
                raise ValueError("overlapping interiors")


def lower(row):
    """Same controls as in 2k, with local interpolation and arithmetic costs."""
    _, l, r, d, e, a, b, quarters, weights, _ = row
    step = Q(quarters, 4)
    offsets = tuple(Q(3*d+j*(e-d), 3000000) for j in range(4))
    bound = c.lower(1, tuple(weights), l, r, a, b, step, offsets=offsets, extra=FRAMES)
    increments = 24*(r-l)/step
    if increments > 2400:
        raise ValueError("too many increments")
    # Remove the general allowance, then charge the same three derivatives
    # at this weight sum and spread width. See Study 2m for the path lengths.
    full = c.allowance(a, b, step)
    scale = Q(sum(map(abs, weights)), 3740000)
    interpolation = scale*(full-Q(".014")+Q(".004")*Q(e-d, 8000)**4)
    arithmetic = Q(".0002") if increments <= 96 else Q(".0017")
    return bound+full-interpolation-arithmetic


def certify():
    """Also check PROFILE and CEILING in calibration.py and sparse_reads.py."""
    coverage()
    if not c.excludes(c.PROFILE, c.TARGET, 25) or not s.excludes(s.CEILING, c.TARGET, ()):
        raise ValueError("ordinary counts do not narrow the model")
    pairs = [[observations(performance(slot, firm), FRAMES) for slot in range(1, 21)]
             for firm in (False, True)]
    narrow = 0
    for row in ROWS:
        if lower(row) <= Q(row[-1], c.UNIT):
            raise ValueError(f"unproved cut in {row[:8]}")
        for pair in pairs[row[0]]:
            if excludes(row, c.TARGET, pair, 2*HIGH+Q(".00001")):
                continue
            if row[0] or not excludes(row, c.TARGET, pair, 2*LOW+Q(".00001")):
                raise ValueError("insufficient separation")
            # A shared first error must be within sqrt(8 HIGH (HIGH-LOW))
            # of sqrt(2) HIGH times the normalised first weight.
            x, y = row[-2][-2:]
            centre_sq = 2*HIGH**2*x*x/(x*x+y*y)
            if not (x > 0 and (START+Q(".1"))**2 <= centre_sq <= (STOP-Q(".1"))**2
                    and 8*HIGH*(HIGH-LOW) < Q(".1")**2):
                raise ValueError("first error could escape the interval")
            narrow += 1
    return len(ROWS), narrow


if __name__ == "__main__":
    print("Boxes and comparisons needing the first-error interval", certify())

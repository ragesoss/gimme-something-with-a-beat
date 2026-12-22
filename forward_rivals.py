# SPDX-License-Identifier: GPL-3.0-only
"""Counterexamples sharing a first reply for Study 2m.

For every first frame except FIRST, one reply works against *every*
later choice at LOW. At FIRST, cover the whole possible failure interval
for every choice except LAST. A final witness caps the fixed pair at HIGH.
"""

from array import array
from fractions import Fraction as Q
import json
from math import isqrt
from pathlib import Path

import adaptive_bridge as old
import calibration as c
import sparse_reads as s
from forward_bridge import FIRST, LAST, LOW, HIGH, START, STOP
from late_pair import observations
from variation import FIRM, WEAK, performance

_TEXT = Path(__file__).with_name("forward_strikes.js").read_text(encoding="utf-8")
DATA = json.loads(_TEXT.partition("const forwardStrikes = ")[2].strip().removesuffix(";"))
UNIT = 10**6
DIV = c.FIXED//UNIT
# Save 20 millionths for prediction error and rounding in both coordinates.
RADIUS = int(LOW*UNIT)-20
SQUARED = 2*RADIUS**2
# Sufficient bounds on the first rival error and the second ideal difference.
LBOX = (1170000, 1890000)
EBOX = (1320000, 1820000)


def paths(group, target):
    """Differences from one target, in millionths. Each row varies only the strike."""
    strength = WEAK[1] if group == "L" else FIRM[0]
    for ms, d, *hits in DATA[group]:
        if len(hits) not in (1, 2):
            raise ValueError("expected a segment or point")
        rows = []
        for h in hits:
            case = ms, strength, Q(d, UNIT), tuple(Q(v, 10000) for v in h), False
            if c.error(case, c.TARGET) >= 25:
                raise ValueError(f"bad original fit {case}")
            rows.append(array("i", ((x-y)//DIV for x, y in zip(s.trace(case), target))))
            if len(rows[-1]) != s.LENGTH:
                raise ValueError("incomplete trace")
        yield rows[0], rows[-1]


def fits(x, y, u, v, slack):
    """Can the rival segment reach the vertical interval [−slack,slack]?

    First coordinates are relative to the chosen first reply. Second
    coordinates are relative to the true motion. Check the endpoints of
    each segment, and allow a crossing of the vertical interval.
    """
    if min(x, u) > RADIUS*3//2 or max(x, u) < -RADIUS*3//2:
        return False
    if (x*x+max(0, abs(y)-slack)**2 <= SQUARED
            or u*u+max(0, abs(v)-slack)**2 <= SQUARED):
        return True
    if x*u < 0 and abs(x*v-y*u) <= slack*abs(x-u):
        return True
    # close() normally allows two RMS radii. Here only the rival's remains.
    return (old.close(x, y-slack, u, v-slack, RADIUS//2)
            or old.close(x, y+slack, u, v+slack, RADIUS//2))


def remaining(segments, first, error, later, *, delta=None, end=None):
    """Keep second frames lacking a witness at this first reply or interval.

    delta shifts predictions from the reference slot to the actual slot.
    For an interval the same segment must work at both ends. The strike
    and second reply can interpolate between the two fits.
    """
    dx = 0 if delta is None else delta[first]
    spare = isqrt(SQUARED-error**2)
    if end is not None:
        spare_end = isqrt(SQUARED-end**2)
    left = list(later)
    for a, b in segments:
        x, u = a[first]+dx, b[first]+dx
        if min(x, u) > error+1500000 or max(x, u) < error-1500000:
            continue
        missed = []
        for j in left:
            dy = 0 if delta is None else delta[j]
            y, v = a[j]+dy, b[j]+dy
            if not fits(x-error, y, u-error, v, spare) or (
                    end is not None and not fits(x-end, y, u-end, v, spare_end)):
                missed.append(j)
        left = missed
        if not left:
            break
    return left


def sweep(segments, starts, box):
    """Prune the triangle of later positions in blocks of 6000 columns."""
    rx, ry = box
    frames = sorted(starts)
    for e in set(starts.values()):
        if isqrt(SQUARED-e*e)+isqrt(SQUARED-rx*rx) < ry:
            raise ValueError("rectangle too large")
    masks = []
    for a, b in segments:
        if a is b:
            continue
        low, high = old.limits(a, b, ry)
        left = array("H")
        right = array("H")
        for i in frames:
            lo, hi = old.interval(a[i]-starts[i], b[i]-starts[i], rx)
            left.append(lo)
            right.append(hi)
        masks.append((low, high, (left, right)))
    for start in range(0, s.LENGTH, 6000):
        stop = min(start+6000, s.LENGTH)
        full = 1 << (stop-start)
        rows = [full-(1 << max(0, i+1-start)) if i+1 < stop else 0 for i in frames]
        if not any(rows):
            continue
        for low, high, first in masks:
            old.prune(rows, low, high, start, stop, first=first)
        for i, mask in zip(frames, rows):
            if not mask:
                continue
            later = []
            while mask:
                bit = mask & -mask
                later.append(start+bit.bit_length()-1)
                mask ^= bit
            missed = remaining(segments, i, starts[i], later)
            if missed:
                raise ValueError(f"missing after {i} at {starts[i]}: {missed[:10]}")


def final_pair(i, slot, error):
    """One additional rival at LAST with a fractional step time."""
    (entry,) = [row for row in DATA["last"] if row[0] == i]
    _, n, t, d, hit = entry
    case = Q(t, UNIT), WEAK[1], Q(d, 10**10), tuple(Q(h, UNIT) for h in hit), False
    if slot != n or i >= LAST or c.error(case, c.TARGET) >= 25:
        raise ValueError("bad fractional witness")
    (x, y), (u, v) = (observations(z, (i, LAST)) for z in (performance(slot, False), case))
    # Use true first velocity + error and the mean of the two second velocities.
    limit = HIGH if i == FIRST else LOW
    if max(error**2, (x+error-u)**2)+((y-v)/2)**2 >= 2*(limit-Q(".00001"))**2:
        raise ValueError(f"fractional witness misses {i}")
    return x+error, (y+v)/2


def check_extra(segments, target, other):
    """Handle other L slots and the interval of replies at the best first frame."""
    count = 0
    fractional = {row[0] for row in DATA["last"]}
    if FIRST not in fractional or not fractional <= other.keys():
        raise ValueError("missing ceiling")
    for i in fractional:
        slot, shift = other[i]
        if i == FIRST and not START <= Q(shift, UNIT) <= STOP:
            raise ValueError("ceiling outside the interval of first errors")
        final_pair(i, slot, Q(shift, UNIT))
    for slot in range(1, 21):
        actual = s.trace(performance(slot, False))
        delta = array("i", ((x-y)//DIV for x, y in zip(target, actual)))
        for i, (n, shift) in other.items():
            if slot != n or i == FIRST:
                continue
            later = range(i+1, s.LENGTH)
            missed = remaining(segments, i, shift, later, delta=delta)
            count += 1
            if set(missed) - ({LAST} if i in fractional else set()):
                raise ValueError(f"missing for L{n} after {i}: {missed[:12]}")
        missed = remaining(segments, FIRST, int(START*UNIT), range(FIRST+1, s.LENGTH),
                           delta=delta, end=int(STOP*UNIT))
        if set(missed)-{LAST}:
            raise ValueError(f"interval misses L{slot}: {missed[:12]}")
    if count != len(other)-1:
        raise ValueError("missing L slot")


def ordinary(group, other):
    firm = group == "E"
    target = list(s.trace(performance(11 if firm else 20, firm)))
    segments = list(paths(group, target))
    if firm:
        first = {i: 0 for i in range(40200, s.LENGTH-1)
                 if i not in LATE_L and i not in LATE_E}
        shifted = {i: -700000 if target[i] > 0 else 700000 for i in LATE_E}
        sweep(segments, first, EBOX)
        sweep(segments, shifted, LBOX)
        return set(first) | set(shifted)
    first = {i: 0 for i in set(range(40200)) | LATE_L if i not in other}
    for i in range(30750, 33800):
        if i in first:
            first[i] = -800000 if target[i] > 0 else 800000
    sweep(segments, first, LBOX)
    check_extra(segments, target, other)
    return set(first) | set(other)


LATE_L = set(DATA["lateL"])
LATE_E = set(DATA["lateE"])


def verify():
    for slot in range(1, 21):
        for firm in (False, True):
            if c.error(performance(slot, firm), c.TARGET) >= 25:
                raise ValueError("true performance misses ordinary readings")
    other = {i: (n, e) for i, n, e in DATA["other"]}
    seen = ordinary("E", other) | ordinary("L", other)
    if seen != set(range(s.LENGTH-1)):
        raise ValueError("incomplete coverage of first frames")
    return len(seen)-1, FIRST, LAST


if __name__ == "__main__":
    print("Other starts and surviving pair", verify())

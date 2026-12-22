# SPDX-License-Identifier: GPL-3.0-only
"""One late reply chooses an earlier frame. See studies/02l-look-back.md.

two(counts, sample) asks for signed bridge velocities in decision order.
The rest checks the two continuous bounds and every fixed pair of frames.
"""

from array import array
from fractions import Fraction as Q
import json
from pathlib import Path

import calibration as c
import sparse_reads as s
from variation import FIRM, WEAK, performance

FIRST = 59787
SPLIT = 1900
BUDGET = Q("1.17")
# Next frame, cut in thousandths, weights in millionths, strength grid.
# The last two weights are in chronological order, earlier frame first.
PLANS = {
    WEAK: (48359, 1941953, (7313, 259, -4450, 761, 2018, -1231, -2, 344,
                          -3575, 982, 8254, -1174, -1822, -5844, 622158, 782764),
           ((4135, 1), (4380, 2), (4800, 2), (5290, 0))),
    FIRM: (31533, 20541, (-75256, -17694, 77807, -6401, -58608, 22061, 22569, -8662,
                         28694, -14634, -83078, 21507, 5537, 68289, 582503, -794366),
           ((4000, 2), (4400, 2), (4800, 1), (5035, 0))),
}


def choose(first):
    """The first answer selects a test. Only a successful test gives a band."""
    return WEAK if Q(first) < SPLIT else FIRM


def confirms(counts, replies, band, rms):
    """Test a particular plan with replies in request order, later first."""
    counts = tuple(map(Q, counts))
    pair = tuple(map(Q, replies))
    rms = Q(rms)
    if len(counts) != 14 or len(pair) != 2 or rms < 0:
        raise ValueError("check report lengths and error allowance")
    _, cut, row, _ = PLANS[band]
    return (c.excludes(c.PROFILE, counts, 25) and s.excludes(s.CEILING, counts, pair)
            and s.short_of(row[:14], row[14:], Q(cut, 1000), counts, pair[::-1], rms))


def two(counts, sample, rms=BUDGET):
    """Necessary strength bounds or None. Supply integers, fractions or decimal strings.

    The original fourteen counts allow 25 counts RMS. Both new answers
    together allow rms counts RMS, including rounding. As in Study 2g,
    the tests do not establish existence for an arbitrary report.
    """
    first = sample(FIRST)
    band = choose(first)
    second = sample(PLANS[band][0])
    if confirms(counts, (first, second), band, rms):
        return band
    return None


def certify():
    """Check the unwanted strengths for every press time, both laws and all strikes.

    The PROFILE and CEILING exclusions are checked in Studies 2g and 2i.
    """
    bounds = {}
    for band, (frame, cut, row, grid) in PLANS.items():
        lows = []
        for (a, step), (b, _) in zip(grid, grid[1:]):
            spans = (900, 1000, 1100) if step == 1 else (900, 1100)
            for left, right in zip(spans, spans[1:]):
                lows.append(c.lower(1, row, left, right, a, b, step, extra=(frame, FIRST)))
        if min(lows) <= Q(cut, 1000):
            raise ValueError(f"failed exclusion at frame {frame}")
        bounds[frame] = min(lows)
    return bounds


# Counterexamples for fixed plans. A segment interpolates two strikes,
# keeping the same instrument, press, tuning and true performance.
SCALE = 10**6
STEPS = 512
BOX = 1998000
FADE = s.LENGTH-192


def rivals():
    text = Path(__file__).with_name("bridge_segments.js").read_text(encoding="utf-8")
    entries = text.partition("const bridgeSegments = ")[2].strip().removesuffix(";")
    for slot, ms, d, *hits in json.loads(entries):
        if len(hits) not in (1, 2):
            raise ValueError("expected a point or segment")
        # Both inner endpoints are outside the required open ends.
        strength = WEAK[1] if slot < 0 else FIRM[0]
        yield slot, tuple((ms, strength, Q(d, SCALE), tuple(Q(x, 10000) for x in h), False)
                          for h in hits)


def residuals():
    """Endpoint minus true velocity in millionths of a count, rounded down."""
    targets = {}
    for slot, cases in rivals():
        if slot not in targets:
            note = performance(abs(slot), slot > 0)
            if c.error(note, c.TARGET) >= 25:
                raise ValueError("true performance misses ordinary readings")
            targets[slot] = list(s.trace(note))
        target = targets[slot]
        traces = []
        for case in cases:
            if c.error(case, c.TARGET) >= 25:
                raise ValueError("rival misses ordinary readings")
            values = array('q', ((x-y)//(c.FIXED//SCALE) for x, y in zip(s.trace(case), target)))
            if len(values) != s.LENGTH:
                raise ValueError("incomplete note")
            traces.append(values)
        yield slot, traces[0], traces[-1]


def interval(x, y, limit=BOX):
    """Indices k in 0..STEPS with |x + (y-x) k/STEPS| <= limit."""
    if x == y:
        return (0, STEPS) if abs(x) <= limit else (1, 0)
    if x > y:
        x, y = -x, -y
    lo = max(0, -((limit+x)*STEPS//(y-x)))
    hi = min(STEPS, (limit-x)*STEPS//(y-x))
    return (lo, hi) if lo <= hi else (1, 0)


def limits(a, b, limit=BOX):
    """Store just two short integers per frame."""
    low = array('H')
    high = array('H')
    for x, y in zip(a, b):
        lo, hi = interval(x, y, limit)
        low.append(lo)
        high.append(hi)
    return low, high


def prune(rows, low, high, start, stop, *, first=None):
    """Remove pairs of frames whose intervals share an index on this segment.

    Bits describe second frames in the current block. A nonempty interval
    [l,h] intersects [a,b] exactly when a <= h and b >= l. Supply first
    when the row frames have different intervals from the column frames.
    """
    begins = [0]*(STEPS+1)
    ends = [0]*(STEPS+1)
    for j in range(start, stop):
        lo, hi = low[j], high[j]
        if lo <= hi:
            bit = 1 << (j-start)
            begins[lo] |= bit
            ends[hi] |= bit
    for k in range(STEPS):
        begins[k+1] |= begins[k]
        ends[STEPS-1-k] |= ends[STEPS-k]
    if first is not None:
        low, high = first
    for i, mask in enumerate(rows):
        if mask and low[i] <= high[i]:
            rows[i] = mask & ~(begins[high[i]] & ends[low[i]])


def close(x, y, u, v, radius):
    """Is a point on [(x,y),(u,v)] within twice the RMS radius of zero?

    Use the perpendicular foot on the segment or the nearest endpoint.
    All inputs are integers in millionths of a count.
    """
    dx, dy = u-x, v-y
    length = dx*dx+dy*dy
    along = -(x*dx+y*dy)
    limit = 8*radius**2
    if along <= 0:
        return x*x+y*y <= limit
    if along >= length:
        return u*u+v*v <= limit
    return (x*dy-y*dx)**2 <= length*limit


def fixed():
    """Check every ordered pair. Return total pairs and those needing the distance test."""
    segments = list(residuals())
    album = [(a, b) for _, a, b in segments]
    clip = [(a, b) for slot, a, b in segments if abs(slot) == 11]
    ranges = [limits(a, b) for a, b in clip if a is not b]
    checked = 0
    for start in range(0, s.LENGTH, 6000):
        stop = min(start+6000, s.LENGTH)
        rows = [(1 << (stop-start))-1]*s.LENGTH
        for low, high in ranges:
            prune(rows, low, high, start, stop)
        for i, mask in enumerate(rows):
            while mask:
                bit = mask & -mask
                j = start+bit.bit_length()-1
                mask ^= bit
                # Before the final fade only the two notes in the clip
                # are needed. After that check two separate bounds.
                checks = ((clip, SCALE),) if max(i, j) < FADE else (
                    (clip, 1050000), (album, 1030000))
                for choices, radius in checks:
                    if not any(close(a[i], a[j], b[i], b[j], radius-100) for a, b in choices):
                        raise ValueError(f"no witness for fixed pair {i}, {j} at {radius}")
                checked += 1
    return s.LENGTH**2, checked


if __name__ == "__main__":
    from late_pair import observations

    for band, (next_frame, *_) in PLANS.items():
        note = performance(11, band == FIRM)
        reply = tuple(map(round, observations(note, (FIRST, next_frame))))
        answers = {FIRST: reply[0], next_frame: reply[1]}
        print("Frames", FIRST, next_frame, "rounded", reply,
              "band", two(c.TARGET, answers.__getitem__))
    for frame, least in certify().items():
        print("Next frame", frame, "lower bound", round(float(least), 6), flush=True)
    print("Fixed pairs and distance checks", fixed())

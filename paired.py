# SPDX-License-Identifier: GPL-3.0-only
"""Two early readings on a moving bridge. See studies/02e-pair.md."""

from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt, prod, sqrt

from damped import (FIXED, IDENTITY, LENGTH, Observation, RATE, RMS, ROUNDING,
                    SCALE, multiply, upper)
from dominance import duals
from fading import (BRIDGE, HALF, LATE, PROBE, PROFILES, SITES, STRING, compact,
                    dynamics, exclude_late, late_rows, prior, step)
from transfer import dot, samples

PAIR = (11086, 2686)  # before the cue, 154 cycles apart
KEEP = (11086, PROBE)
FOUR = (2904, 2686)
QUARTER = (2700, 2686)
SHIFT = (11100, 2700)
RISE = RATE//50
NODES = (4, 5, 6, 8, 10, 11, 12)
PAD = int(SCALE*ROUNDING)


def readings(source, probes=PAIR, gradual=False):
    start = PROFILES.index(source)*(LENGTH+RATE//5)+RATE
    name = "02-press.wav" if gradual else "02-fading.wav"
    return samples(name, [start+k for k in LATE]+[start-p for p in probes])


def ramp(loss, label, gamma, *, play=None, forward=False, spread=0):
    """Solve the linear rise with a local power series on each subinterval.

    With a player state return audio and the final state. Otherwise propagate
    eight basis states, returning the inverse map by default or the forward map.
    """
    reverse = play is None and not forward
    count = 64 if play is None else RISE
    velocity = 4+SITES[label][1]
    dt = Q(-RISE if reverse else RISE, RATE*count)
    # In local time [0, 1], matrix = A + t B. B has just one entry.
    matrix = dynamics(loss, label, gamma if reverse else 0, spread)
    slope = -abs(dt)*gamma/count
    b = round(FIXED*slope)
    rows = [tuple((j, round(x*dt*FIXED)) for j, x in enumerate(row) if x)
            for row in matrix]
    zero = (0,)*(8 if play is None else 1)
    state = IDENTITY if play is None else tuple((round(x*FIXED),) for x in play)
    audio = []
    for i in range(count):
        if play is not None:
            audio.append(state[-1][0]/FIXED)
        total = [list(r) for r in state]
        prev, term = zero, state
        for k in range(1, 25 if play is None else 15):
            nxt = []
            for j, row in enumerate(rows):
                values = [0]*len(zero)
                for index, a in row:
                    for n, x in enumerate(term[index]):
                        values[n] += a*x
                if j == velocity:
                    for n, x in enumerate(prev):
                        values[n] += b*(i*term[j][n]+x)
                coeff = tuple(x//(k*FIXED) for x in values)
                for n, x in enumerate(coeff):
                    total[j][n] += x
                nxt.append(coeff)
            prev, term = term[velocity], nxt
        state = tuple(map(tuple, total))
    if play is None:
        return state
    return audio, [row[0]/FIXED for row in state]


@lru_cache(maxsize=32)
def correction(loss, label, gamma):
    """Turn post-contact motion at the midpoint into pre-contact motion there."""
    left = step(loss, label, 0, RISE//2)
    right = step(loss, label, gamma, RISE//2)
    return multiply(left, multiply(ramp(loss, label, gamma), right))


@lru_cache(maxsize=1024)
def rewind(loss, label, gamma):
    if not 4 <= gamma <= 12:
        raise ValueError("strength outside [4,12]")
    if gamma in NODES:
        return correction(loss, label, gamma)
    weights = [prod(Q(gamma-j, i-j) for j in NODES if i != j) for i in NODES]
    tables = [correction(loss, label, g) for g in NODES]
    return tuple(tuple(round(dot(weights, v)) for v in zip(*rows)) for rows in zip(*tables))


@lru_cache(maxsize=64)
def sensors(loss, label, probes):
    """Early rows referred to 900 ms. Split long steps to keep the same bounds."""
    rows = []
    for p in probes:
        if not HALF+RISE//2 <= p <= HALF+16200:
            raise ValueError("probes must precede the earliest rise and fit two steps")
        half = step(loss, label, 0, Q(HALF-p, 2))
        rows.append(multiply((half[-1],), half)[0])
    return tuple(rows)


def fit(source, probes, ms, gamma, rise, *, gradual=False):
    """Least residual bounds in counts. Use the true site and profile for witnesses."""
    if len(probes) != 2 or not 900 <= ms <= 1100 or not 4 <= gamma <= 12:
        raise ValueError("outside the contact window or strength range")
    u = 24*(ms-900)
    pre = multiply(sensors(source, STRING, probes), step(source, STRING, 0, -u))
    if rise:
        pre = multiply(pre, rewind(source, STRING, gamma))
    rows = late_rows(source, STRING, gamma)+tuple(
        compact(row) for row in multiply(pre, step(source, STRING, gamma, u)))
    return Observation(rows, rows, ROUNDING).bounds(readings(source, probes, gradual))


# Subdivision times in 1/4096 ms from 900 ms, with strengths in 1/4096 per s.
UNIT = 4096
EPS = isqrt(14*RMS**2)+1


@lru_cache(maxsize=16384)
def evolution(loss, label, strength, t):
    """Build a propagation from powers of two in the time grid."""
    if t == 0:
        return IDENTITY
    bit = t & -t
    if t == bit:
        return step(loss, label, Q(strength, UNIT), Q((24 if strength else -24)*t, UNIT))
    return multiply(evolution(loss, label, strength, t-bit),
                    evolution(loss, label, strength, bit))


@lru_cache(maxsize=4096)
def past(loss, label, probes, t):
    return multiply(sensors(loss, label, probes), evolution(loss, label, 0, t))


@lru_cache(maxsize=16384)
def probes_at(loss, label, probes, strength, t):
    back = past(loss, label, probes, t)
    forward = evolution(loss, label, strength, t)
    early = multiply(back, forward)
    through = multiply(back, rewind(loss, label, Q(strength, UNIT)))
    gradual = multiply(through, forward)
    return tuple(map(compact, early)), tuple(map(compact, gradual))


def length(v):
    """Outward Euclidean norm of an integer vector, in its own units."""
    return isqrt(sum(x*x for x in v))+1


def ceildiv(a, b):
    return -(-a//b)


class Tail:
    """One strength interval. All times and both contact laws share the same tail."""

    def __init__(self, loss, label, a, b, records):
        self.ends = [late_rows(loss, label, Q(g, UNIT)) for g in (a, b)]
        self.data = records
        self.curve = ceildiv((b-a)**2*SCALE, 8*a*a)
        # Use floating point to propose a left inverse. Verify it with integers.
        cols = [tuple((x+y)/(2*SCALE) for x, y in zip(u, v))
                for u, v in zip(zip(*self.ends[0]), zip(*self.ends[1]))]
        inv = duals(cols)
        pinv = [tuple(round(v*SCALE) for v in row) for row in inv]
        self.columns = tuple(zip(*pinv))
        gain = length(x for row in pinv for x in row)
        defect = max(length(SCALE**2*(i == j)-dot(row, col)
                            for i, row in enumerate(pinv)
                            for j, col in enumerate(zip(*end))) for end in self.ends)
        defect += gain*(4*self.curve+PAD)
        self.cap = None
        if defect >= SCALE**2:
            return
        size = max(length(dot(r, data[:-2]) for r in pinv) for data in records)
        self.cap = ceildiv((size+EPS*gain)*SCALE, SCALE**2-defect)
        self.penalty = ceildiv(defect*self.cap, SCALE)
        self.inv = tuple(zip(*inv))
        self.state = tuple(dot(row, records[0][:-2]) for row in inv)
        self.resid = tuple(y-dot(row, self.state)
                           for y, row in zip(records[0][:-2], zip(*cols)))

    def weights(self, early):
        """A residual direction from updating a least squares fit by two rows."""
        a, b = [tuple((x+y)/(2*SCALE) for x, y in zip(u, v))
                for u, v in zip(early[0][0], early[1][0])]
        u = tuple(dot(a, col) for col in self.inv)
        v = tuple(dot(b, col) for col in self.inv)
        m, n, cross = 1+dot(u, u), 1+dot(v, v), dot(u, v)
        first = self.data[0][-2]-dot(a, self.state)
        last = self.data[0][-1]-dot(b, self.state)
        det = m*n-cross**2
        s, t = (n*first-cross*last)/det, (m*last-cross*first)/det
        w = [r-s*x-t*y for r, x, y in zip(self.resid, u, v)]+[s, t]
        scale = SCALE/sqrt(dot(w, w))
        return tuple(round(x*scale) for x in w)

    def margin(self, early):
        """Guaranteed excess, omitting only the timing term. Units of SCALE cubed."""
        w = self.weights(early)
        minimum = None
        for end, alternatives in zip(self.ends, early):
            for rows in alternatives:
                # r = w M, v = w - r P. P ignores the two early samples.
                r = tuple(dot(w, col) for col in zip(*end, *rows))
                v = tuple(x*SCALE**2-dot(r, col) for x, col in zip(w, self.columns))
                v += (w[-2]*SCALE**2, w[-1]*SCALE**2)
                gap = min(dot(v, y) for y in self.data)-EPS*length(v)-self.penalty*length(r)
                minimum = gap if minimum is None else min(gap, minimum)
        early_size = abs(w[-2])+abs(w[-1])
        err = (length(w[:-2])+early_size)*(4*self.curve+PAD)
        return minimum-self.cap*err*SCALE, w[-2:]


def timing(loss, label, probes, mid, half, b, weights):
    """Variation of the weighted early row over the time cell, in SCALE²."""
    if length(weights) > 2*SCALE:
        raise ValueError("weights outside the rounding bound")
    rows = past(loss, label, probes, mid)
    row = tuple(dot(weights, v)//FIXED for v in zip(*rows))
    d = SITES[label][1]
    span = 1000*UNIT
    # Bound motion at the touched coordinate, including the rise's half-width.
    peak = length((row[d], row[d+4]))+4
    peak += ceildiv(7*(half+10*UNIT)*(length(row)+4), span)
    return ceildiv(14*b*half*peak*SCALE, 10*UNIT*span)


def cover(source, loss, label, windows, probes=PAIR):
    """Exclude closed intervals of midpoints for both recordings and both laws."""
    if probes not in (KEEP, PAIR) or label not in (STRING, BRIDGE):
        raise ValueError("outside the certified sensor pairs and sites")
    records = [readings(source, probes, gradual=g) for g in (False, True)]
    cells = 0

    @lru_cache(None)
    def tail(a, b):
        return Tail(loss, label, a, b, records)

    def visit(a, b, left, right):
        nonlocal cells
        cells += 1
        box = tail(a, b)
        mid = (left+right)//2
        if box.cap is not None:
            early = [probes_at(loss, label, probes, g, mid) for g in (a, b)]
            gap, weights = box.margin(early)
            error = timing(loss, label, probes, mid, max(right-mid, mid-left),
                           b, weights)*box.cap*SCALE
            if gap > error:
                return
            if gap > 0 and right-left > 1:
                visit(a, b, left, mid)
                visit(a, b, mid, right)
                return
        if b-a <= 1:
            raise ValueError(f"unresolved at strength {a/UNIT}, time {900+mid/UNIT} ms")
        centre = (a+b)//2
        visit(a, centre, left, right)
        visit(centre, b, left, right)

    for start, stop in windows:
        if not 900 <= start <= stop <= 1100:
            raise ValueError("outside the midpoint window")
        visit(4*UNIT, 12*UNIT, (start-900)*UNIT, (stop-900)*UNIT)
    return cells


# For each pair and recording, two witnesses (midpoint in ms, strength in
# hundredths per second) and an outer interval. The observations are the
# same for either history within each test. No state carries across tests.
LIMITS = {
    KEEP: (((930, 767), (1085, 991), (924, 1092)),
           ((927, 764), (1088, 980), (924, 1092))),
    PAIR: (((946, 766), (1070, 940), (944, 1074)),
           ((944, 765), (1074, 942), (943, 1077))),
}
CONTROLS = {
    FOUR: ((900, 750), (1100, 1000)),
    QUARTER: ((900, 750), (1100, 980)),
    SHIFT: ((900, 800), (1100, 800)),
}


def shifted_quarter(source, ms):
    """Study 3f's 13+2 test, moving both new frames 88 cycles earlier."""
    if ms not in (900, 1100):
        raise ValueError("choose an endpoint")
    extra = tuple(RATE-(frame-4800) for frame in (23381, 23395))
    probes = (PROBE, *extra)
    gamma = Q(((709, 1033), (724, 1005))[PROFILES.index(source)][ms == 1100], 100)
    rows = late_rows(source, STRING, gamma)+tuple(
        prior(source, STRING, gamma, p, 24*(ms-1000)) for p in probes)
    y = readings(source, probes)
    # The factor ten only chooses a trial state. Test it on unscaled data.
    weights = (1,)*13+(10, 10)
    scaled = [tuple(w*v for v in row) for w, row in zip(weights, rows)]
    state, _ = Observation(scaled, scaled, 10*ROUNDING).fit([w*x for w, x in zip(weights, y)])
    err = [abs(x-dot(row, state)/SCALE) for x, row in zip(y, rows)]
    pad = ROUNDING*upper(dot(state, state))
    return upper(dot(err[:13], err[:13])/13)+pad, max(err[13:])+pad


def witness(source, probes, ms, strength):
    """Worst upper residual over the four combinations of source and fitted law."""
    upper = max(fit(source, probes, ms, Q(strength, 100), rise, gradual=gradual)[1]
                for gradual in (False, True) for rise in (False, True))
    if upper**2 > 14*RMS**2:
        raise ValueError("the proposed witness exceeds the budget")
    return upper


def certify(source):
    """Return subdivision counts. Any unresolved alternative raises."""
    # The two rendered tails differ by less than two counts in Euclidean norm.
    a, b = [readings(source, gradual=g)[:-2] for g in (False, True)]
    if sum((x-y)**2 for x, y in zip(a, b)) >= 4:
        raise ValueError("recheck the tail allowance")
    tail_cells = sum(exclude_late(loss, label, source=source, budget2=(EPS+2)**2)
                     for loss in PROFILES for label in SITES if label not in (STRING, BRIDGE))
    counts = {}
    for probes, bounds in LIMITS.items():
        first, last, (lo, hi) = bounds[PROFILES.index(source)]
        for point in (first, last):
            witness(source, probes, *point)
        counts[probes] = sum(
            cover(source, loss, label,
                  [(900, lo), (hi, 1100)] if loss == source and label == STRING
                  else [(900, 1100)], probes)
            for loss in PROFILES for label in (STRING, BRIDGE))
    return tail_cells, counts


if __name__ == "__main__":
    for index, source in enumerate(PROFILES):
        print("Natural losses", tuple(map(float, source)))
        print("Subdivisions", certify(source))
        for ms in (900, 1100):
            print("Earlier quarter cycle", ms, tuple(map(float, shifted_quarter(source, ms))))
        for probes in (*LIMITS, *CONTROLS):
            print("Frames before beat", probes, "counts", readings(source, probes)[-2:])
            points = LIMITS[probes][index][:2] if probes in LIMITS else CONTROLS[probes]
            for point in points:
                error = witness(source, probes, *point)
                print("  ms", point[0], "strength", point[1]/100, "RMS", float(error)/sqrt(14))

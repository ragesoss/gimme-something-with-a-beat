# SPDX-License-Identifier: GPL-3.0-only
"""An uncertain contact in a fading unison. See studies/02d-fading.md.

The state used for fitting is the post-contact trajectory extrapolated to
the start of the timing window. It is free, and the twelve late rows are
independent of the contact time. An earlier row must cross the switch.
"""

from fractions import Fraction as Q
from functools import lru_cache
from math import sqrt

from damped import (A, B, FIXED, HOP, LABELS, LENGTH, PI, RATE, RMS, ROUNDING, SCALE,
                    Observation, exponential, generator, multiply, upper)
from transfer import dot, samples

COMMON = (1, 1, 1, 1)
UNEQUAL = (Q(1, 2), 1, Q(3, 2), Q(4, 5))
PROFILES = (COMMON, UNEQUAL)
HALF = RATE//10  # frames either side of the one-second cue
LATE = tuple(k*HOP for k in range(1, 13))
PROBE = 2*HOP-14
CELLS = 80
BUDGET2 = 13*RMS**2
BRIDGE, STRING = "A bridge", "B middle"
SITES = {key: val for key, val in LABELS.items() if key != "ringing"}
SITES.update({"A free": (A, 0), "B free": (B, 0)})


def readings(loss, before=0):
    if before and not HALF < before <= 2*HOP:
        raise ValueError("the probe must precede every possible contact")
    start = PROFILES.index(loss)*(LENGTH+RATE//5)+RATE
    offsets = (-before, *LATE) if before else LATE
    return samples("02-fading.wav", (start+k for k in offsets))


def dynamics(loss, label, gamma, spread=0):
    """Shift d by spread in the three-string matrix, leaving g unchanged."""
    if loss not in PROFILES or (gamma and label.endswith("free")):
        raise ValueError("outside the propagation bounds")
    model, site = SITES[label]
    m = generator(model, site, Q(gamma))
    m[4][0] += PI*spread
    m[6][2] -= PI*spread
    for j, rate in enumerate(loss, 4):
        m[j][j] -= rate
    return m


@lru_cache(maxsize=1024)
def step(loss, label, gamma, frames):
    """One propagation. Only natural losses run backwards."""
    if not -8100 <= frames <= 5700 or (gamma and frames < 0):
        raise ValueError("outside the propagation bounds")
    return exponential(dynamics(loss, label, gamma), frames, 13)


def compact(row):
    return tuple(x//(FIXED//SCALE) for x in row)


@lru_cache(maxsize=1024)
def late_rows(loss, label, gamma):
    hop = step(loss, label, gamma, HOP)
    row = step(loss, label, gamma, HOP+HALF)[-1]
    result = [compact(row)]
    for _ in LATE[1:]:
        row, = multiply((row,), hop)
        result.append(compact(row))
    return tuple(result)


def prior(loss, label, gamma, before, offset):
    """One early observation given contact 'offset' frames from the cue."""
    if not HALF < before <= 2*HOP or abs(offset) > HALF:
        raise ValueError("check probe and contact window")
    backwards = step(loss, label, 0, -before-offset)[-1]
    forwards = step(loss, label, gamma, HALF+offset)
    return compact(multiply((backwards,), forwards)[0])


def fit(loss, label, gamma, before=0, offset=0, *, source=None):
    """Bounds on the least Euclidean error at fixed parameters, in counts."""
    rows = late_rows(loss, label, gamma)
    if before:
        rows = (prior(loss, label, gamma, before, offset), *rows)
    return Observation(rows, rows, ROUNDING).bounds(readings(loss if source is None else source, before))


def late_box(left, right, curve):
    diff2 = sum((x-y)**2 for a, b in zip(left, right) for x, y in zip(a, b))
    return Observation(left, right, upper(diff2)/(2*SCALE) + 4*curve + ROUNDING)


def exclude_late(loss, label, *, source=None, budget2=BUDGET2):
    """Reject a rival on the twelve later samples with the full error budget."""
    y = readings(loss if source is None else source)
    if label.endswith("free"):
        if fit(loss, label, 0, source=source)[0]**2 <= budget2:
            raise ValueError("free motion unresolved")
        return 1

    def visit(a, b, depth):
        box = late_box(late_rows(loss, label, a), late_rows(loss, label, b),
                       (b-a)**2/(8*a*a))
        if box.bounds(y)[0]**2 > budget2:
            return 1
        if not depth:
            raise ValueError(f"unresolved {label} at {a} to {b}")
        mid = (a+b)/2
        return visit(a, mid, depth-1)+visit(mid, b, depth-1)

    return visit(Q(4), Q(12), 14)


@lru_cache(maxsize=4)
def earlier_rows(loss, gamma, before):
    """A bridge. Propagate each factor of the early row over the time cells."""
    if not HALF < before <= 2*HOP:
        raise ValueError("probe must precede the window")
    h = Q(2*HALF, CELLS)
    back = step(loss, BRIDGE, 0, HALF-before-h/2)[-1]
    forward = step(loss, BRIDGE, gamma, h/2)
    past = step(loss, BRIDGE, 0, -h)
    future = step(loss, BRIDGE, gamma, h)
    result = []
    for _ in range(CELLS):
        result.append(compact(multiply((back,), forward)[0]))
        back, = multiply((back,), past)
        forward = multiply(forward, future)
    return tuple(result)


def state_cap(box, y):
    """Bound the extrapolated state of any feasible fit, using the tail alone."""
    state, _ = box.fit(y)
    if box.radius*box.gain >= 1:
        raise ValueError("state bound unresolved")
    return (upper(dot(state, state))+box.gain*upper(BUDGET2))/(1-box.radius*box.gain)


def reject_bridge(loss, before=PROBE, *, on_cue=False, source=None):
    """Exclude A bridge for every allowed strength and time, or raise.

    Each linear combination w of later readings is a separate predictor
    for one earlier count. Even a rounded w works if the inequality holds.
    Return the smallest certified gap in counts across all rectangles.
    """
    z, *y = readings(loss if source is None else source, before)
    epsilon = upper(BUDGET2)
    gaps = []
    for k in range(16, 48):
        a, b = Q(k, 4), Q(k+1, 4)
        curve = (b-a)**2/(8*a*a)
        endpoints = tuple(late_rows(loss, BRIDGE, g) for g in (a, b))
        box = late_box(*endpoints, curve)
        cap = state_cap(box, y)
        # Integer approximation to SCALE times the centre pseudoinverse.
        pinv = tuple(tuple(round(2*SCALE**2*dot(r, col)) for col in zip(*box.columns))
                     for r in box.inv)
        if on_cue:
            mids = [(prior(loss, BRIDGE, g, before, 0),) for g in (a, b)]
            time_error = 0
        else:
            mids = [earlier_rows(loss, g, before) for g in (a, b)]
            time_error = 2*b*Q(HALF, RATE*CELLS)
        for i, (r, s) in enumerate(zip(*mids)):
            centre = [x+y for x, y in zip(r, s)]
            w = tuple(dot(centre, col)//(2*SCALE) for col in zip(*pinv))
            size = upper(dot(w, w))/SCALE
            error = epsilon*upper(SCALE**2+dot(w, w))/SCALE
            mismatch = 0
            for row, matrix in zip((r, s), endpoints):
                delta = [x*SCALE-dot(w, col) for x, col in zip(row, zip(*matrix))]
                mismatch = max(mismatch, upper(dot(delta, delta))/SCALE**2)
            mismatch += (2+4*size)*curve + ROUNDING*(1+size) + time_error
            gap = Q(abs(z*SCALE-dot(w, y)), SCALE) - error - cap*mismatch
            if gap <= 0:
                raise ValueError(f"unresolved strength {a} to {b}, time cell {i}")
            gaps.append(gap)
    return min(gaps)


def exclude_late_contact(source, loss):
    """With gamma=8, exclude all contact times from 60 to 100 ms late.

    At the midpoint of each interval, predict the preceding count from
    the tail. Add a multiple of its least squares residual to the predictor
    to account for the error budget already used up in fitting the tail.
    """
    z, *y = readings(source, PROBE)
    late = late_rows(loss, STRING, 8)
    box = Observation(late, late, ROUNDING)
    state, _ = box.fit(y)
    cap = state_cap(box, y)
    epsilon = upper(BUDGET2)
    residual = [v-Q(dot(row, state), SCALE) for v, row in zip(y, late)]

    def visit(lo, hi, depth):
        row = prior(loss, STRING, 8, PROBE, (lo+hi)/2)
        # w C = r for the rounded sensor rows. The residual annihilates C.
        coeff = [2*dot(row, col) for col in box.inv]
        w = [dot(coeff, col) for col in zip(*box.columns)]
        innovation = z-dot(w, y)
        if innovation:
            factor = (1+dot(w, w))/innovation
            w = [a-factor*e for a, e in zip(w, residual)]
        error = epsilon*upper(1+dot(w, w))
        variation = 16*(hi-lo)/(2*RATE) + ROUNDING*(1+upper(dot(w, w)))
        if abs(z-dot(w, y)) > error+variation*cap:
            return 1
        if not depth:
            raise ValueError(f"unresolved late contact between {lo} and {hi} frames")
        mid = (lo+hi)/2
        return visit(lo, mid, depth-1)+visit(mid, hi, depth-1)

    return visit(Q(1440), Q(HALF), 16)


def survivors(source):
    """All feasible (profile, instrument and site) pairs on these two recordings.

    Construct witnesses for the accepted rows. Rejections use the entire
    strength interval, and for the bridge the entire timing window as well.
    """
    winners = set()
    for loss in PROFILES:
        for label in SITES:
            strengths = (0,) if label.endswith("free") else (8, Q(15, 2))
            if any(fit(loss, label, g, PROBE, source=source)[1]**2 <= BUDGET2
                   for g in strengths):
                winners.add((loss, label))
            elif label == BRIDGE and fit(loss, label, 8, source=source)[1]**2 <= BUDGET2:
                reject_bridge(loss, source=source)
            else:
                exclude_late(loss, label, source=source)
    return winners


def main():
    for source in PROFILES:
        print("Natural loss", tuple(map(float, source)))
        print("Readings", readings(source, PROBE))
        options = survivors(source)
        print("Fits", [(tuple(map(float, p)), label) for p, label in sorted(options)])
        for loss, label in sorted(options):
            print("At strength 8, exclude 60 to 100 ms late in",
                  exclude_late_contact(source, loss), "intervals")
        for label, before, offset, gamma in (
            (BRIDGE, 0, 0, 8), (STRING, 0, 0, 8),
            (BRIDGE, HOP, -HALF, 8), (STRING, PROBE, -HALF, 7),
            (STRING, PROBE, 0, 8), (STRING, PROBE, HALF, 10),
            (STRING, PROBE, -HALF, 8), (STRING, PROBE, 1392, 8),
        ):
            lo, hi = fit(source, label, gamma, before, offset)
            n = 12+bool(before)
            print(label, before, offset, gamma, "RMS", float(lo)/sqrt(n), float(hi)/sqrt(n))
    print("On cue only, first profile, 2850 frames", float(reject_bridge(COMMON, HOP, on_cue=True)))


if __name__ == "__main__":
    main()

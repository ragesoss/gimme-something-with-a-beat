# SPDX-License-Identifier: GPL-3.0-only
"""Study 3f. Try the frames from Study 3e on the notes from Study 2d.

Keep the thirteen observations and their shared error budget. Each new
reading has a separate allowance of ten counts. Check entire intervals of
contact times across the whole strength range.
"""

from fractions import Fraction as Q
from functools import lru_cache

import fading as f
from detuning import THREE, NOISE
from transfer import dot, samples

QUARTER = (23381, 23395)
ENDS = (-f.HALF, f.HALF)
# Positions (scaled) and velocities of the post-contact state extrapolated
# to 900 ms. All entries rounded to thousandths.
WITH_THREE = (
    (7, (5835746, -202706, -5726810, 5088568, -522048, 1951827, -486629, 133490)),
    (10, (5487178, 377235, -5583107, 6152392, -329045, 4360946, -413087, -118312)),
)

# Frame 23381 alone. The states above already work for 23395 alone.
WITH_FIRST = (
    (7, (5663658, 604559, -5889744, 5055601, -396737, 2002084, -597325, -252888)),
    (Q(41, 4), (5662238, -743925, -5414378, 6146625, -379056, 4337078, -291609, 325413)),
)
# Both quarter-cycle readings, at 955 and 1055 ms on each clip.
INTERIOR = (-45*24, 55*24)
WITH_BOTH = {
    f.COMMON: (
        (Q(57, 8), (5749936, 23793, -5733233, 5229536, -526557, 2264897, -556990, 25926)),
        (Q(19, 2), (5648880, -17979, -5624248, 5611971, -234583, 2983963, -256295, 38744)),
    ),
    f.UNEQUAL: (
        (Q(29, 4), (6567337, 36312, -5285139, 5503834, -798483, 2144919, -186895, 653913)),
        (Q(37, 4), (6485707, -178388, -5140522, 5876773, -550965, 2916364, 61314, 699890)),
    ),
}


def observed(source, frames):
    start = f.PROFILES.index(source)*(f.LENGTH+f.RATE//5)
    return samples("02-fading.wav", [start+i for i in frames])


def original(loss, gamma, offset):
    return (f.prior(loss, f.STRING, gamma, f.PROBE, offset),
            *f.late_rows(loss, f.STRING, gamma))


def probe(loss, gamma, offset, frame):
    """Obtain one extra bridge velocity row, before or after contact."""
    t = frame-f.RATE
    if not -f.HALF <= t <= f.HALF or abs(offset) > f.HALF:
        raise ValueError("expected a reading and contact in the timing window")
    if t >= offset:
        return f.compact(f.step(loss, f.STRING, gamma, t+f.HALF)[-1])
    free = f.step(loss, f.STRING, 0, t-offset)[-1]
    part = f.step(loss, f.STRING, gamma, f.HALF+offset)
    return f.compact(f.multiply((free,), part)[0])


def errors(loss, gamma, offset, state, frames):
    """Upper bounds on original RMS and maximum individual extra error."""
    pad = f.ROUNDING*f.upper(dot(state, state))
    y = f.readings(loss, f.PROBE)
    residual = [a-dot(r, state)/f.SCALE for a, r in zip(y, original(loss, gamma, offset))]
    extra = [abs(v-dot(probe(loss, gamma, offset, i), state)/f.SCALE)
             for i, v in zip(frames, observed(loss, frames))]
    return f.upper(dot(residual, residual)/13)+pad, max(extra)+pad


def on_beat(loss):
    rows = original(loss, 8, 0)
    state, _ = f.Observation(rows, rows, f.ROUNDING).fit(f.readings(loss, f.PROBE))
    return errors(loss, 8, 0, state, tuple(THREE)+QUARTER)


def fits(loss, offsets, witnesses, frames):
    for offset, (gamma, values) in zip(offsets, witnesses, strict=True):
        state = tuple(Q(i, 1000) for i in values)
        yield errors(loss, gamma, offset, state, frames)


# (first frame, frames per cell, number of cells), relative to the cue.
# Both probes follow the early strip and precede the late strip.
STRIPS = {-f.HALF: (-f.HALF, 2, 540), f.HALF: (1800, 1, 600)}


@lru_cache(maxsize=4)
def backward(loss, end):
    """Pre-contact parts of rows at successive time midpoints."""
    start, stride, count = STRIPS[end]
    frames = [-f.PROBE]
    if end > 0:
        frames.extend(i-f.RATE for i in QUARTER)
    rows = tuple(f.step(loss, f.STRING, 0, t-start-Q(stride, 2))[-1] for t in frames)
    past = f.step(loss, f.STRING, 0, -stride)
    result = []
    for _ in range(count):
        result.append(rows)
        rows = f.multiply(rows, past)
    return tuple(result)


@lru_cache(maxsize=128)
def trajectory(loss, gamma, end):
    """Early row and both probes in the extrapolated coordinates of 2d."""
    start, stride, _ = STRIPS[end]
    part = f.step(loss, f.STRING, gamma, f.HALF+start+Q(stride, 2))
    future = f.step(loss, f.STRING, gamma, stride)
    if end < 0:
        extra = tuple(probe(loss, gamma, end, i) for i in QUARTER)
    result = []
    for rows in backward(loss, end):
        moved = f.multiply(rows, part)
        pair = extra if end < 0 else tuple(map(f.compact, moved[1:]))
        result.append((f.compact(moved[0]), *pair))
        part = f.multiply(part, future)
    return tuple(result)


def exclude(source, loss, end):
    """Reject an entire strip of times at all strengths, or raise.

    Use a rounded residual as a linear combination of observations which
    would be too large for any state fitting the twelve tail readings.
    Check its norm on every time cell and interpolate in strength.
    """
    if end not in ENDS:
        raise ValueError("check a strip at one end of the window")
    _, stride, count = STRIPS[end]
    y = (*f.readings(source, f.PROBE), *observed(source, QUARTER))
    epsilon = f.upper(f.BUDGET2)
    # Give both probes twice the weight when choosing a direction.
    # The exclusion itself uses the original separate error allowances.
    scaled = (*y[:-2], 2*y[-2], 2*y[-1])

    def visit(a, b, depth):
        tail = tuple(f.late_rows(loss, f.STRING, g) for g in (a, b))
        curve = (b-a)**2/(8*a*a)
        box = f.late_box(*tail, curve)
        if box.bounds(y[1:-2])[0]**2 > f.BUDGET2:
            return 1

        def check(lo, hi):
            # Choose weights at one representative time in this group.
            rows = []
            for path, late in zip(paths, tail):
                early, first, second = path[(lo+hi)//2]
                pair = [tuple(2*v for v in row) for row in (first, second)]
                rows.append((early, *late, *pair))
            centre = f.Observation(*rows, 0)
            state, _ = centre.fit(scaled)
            w = tuple(round(2*f.SCALE*v-dot(row, state))
                      for v, row in zip(scaled, zip(*centre.columns)))
            w = (*w[:-2], 2*w[-2], 2*w[-1])
            size = f.upper(dot(w, w))
            extra = abs(w[-2])+abs(w[-1])
            error = epsilon*f.upper(dot(w[:-2], w[:-2])) + NOISE*extra
            change = b*stride*(abs(w[0])+(extra if end > 0 else 0))/f.RATE
            slack = ((abs(dot(w, y))-error)/cap
                     -size*(5*curve+2*f.ROUNDING)-change)
            if slack <= 0:
                return False
            limit = int((slack*f.SCALE)**2)
            for late, path in zip(tail, paths):
                base = [dot(w[1:-2], col) for col in zip(*late)]
                for early, first, second in path[lo:hi]:
                    m = [x+w[0]*u+w[-2]*v+w[-1]*z
                         for x, u, v, z in zip(base, early, first, second)]
                    if dot(m, m) >= limit:
                        mid = (lo+hi)//2
                        return hi-lo > 5 and check(lo, mid) and check(mid, hi)
            return True

        if box.radius*box.gain < 1:
            cap = f.state_cap(box, y[1:-2])
            paths = tuple(trajectory(loss, g, end) for g in (a, b))
            if check(0, count):
                return 1
        if not depth:
            raise ValueError(f"unresolved strength interval {a} to {b}")
        mid = (a+b)/2
        return visit(a, mid, depth-1)+visit(mid, b, depth-1)

    return visit(Q(4), Q(12), 14)


def report(loss, offsets, witnesses, frames):
    for t, bounds in zip(offsets, fits(loss, offsets, witnesses, frames)):
        print(f"  {1000+t//24} ms, old RMS {float(bounds[0]):.6f}, "
              f"largest new error {float(bounds[1]):.6f}")


if __name__ == "__main__":
    print("Three raw readings, common loss")
    report(f.COMMON, ENDS, WITH_THREE, tuple(THREE))
    print("First of the quarter-cycle readings alone, common loss")
    report(f.COMMON, ENDS, WITH_FIRST, QUARTER[:1])
    for source in f.PROFILES:
        print("Quarter cycle", observed(source, QUARTER), "on beat", tuple(map(float, on_beat(source))))
        report(source, INTERIOR, WITH_BOTH[source], QUARTER)
        for loss in f.PROFILES:
            print("  profile", tuple(map(float, loss)), "strength intervals per time strip",
                  [exclude(source, loss, offset) for offset in ENDS])

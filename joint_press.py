# SPDX-License-Identifier: GPL-3.0-only
"""Study 3g. Time and shape of a press, with free phases and levels.

All times here are effective midpoints in milliseconds. Only the original
49 readings enter the design bounds. The two worked examples also use
three raw counts each from the listening file.
"""

from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby
from math import cos, inf, isfinite, sin, sqrt, tau

from contact import MODES, NOMINAL, RATE, STRIDE, readings
from dominance import combine, dot, duals, norm
from phase import OLD, TARGET
from transfer import samples

BUDGET = 175.
HALF = 10  # ms, half the length of the gradual press
PER_MS = RATE//1000
LENGTH = 3*RATE//2
TICKS = 50  # subdivisions per ms
MIN_MS, MAX_MS = 800, 1050
FRAMES = tuple(TARGET+round(j*RATE/440) for j in range(-13, 13))
EXAMPLE = tuple(FRAMES[j] for j in (8, 13, 17))  # -5, 0 and +4 cycles
PAIRS = tuple((j, j+gap) for gap in (9, 4, 5) for j in range(len(FRAMES)-gap))
LONG = len(FRAMES)-9
# Quadratures at the start in order A1, B1, A2, B2. Both midpoints are
# 978 ms. See the full-note ambiguity in studies/03g-joint-press.md.
RIVALS = (
    (7993.410, -10.953, 2671.437, -824.629, 1579.107, -5606.507, 2068.309, 342.662),
    (7974.780, -13.263, 2681.149, -823.390, 1574.920, -5590.614, 2075.841, 314.000),
)


@lru_cache(maxsize=128)
def free(frame):
    values = []
    for h, _, r in MODES:
        scale = float(r)**(frame/STRIDE)
        angle = tau*(11*h*frame % 600)/600
        values.extend((scale*cos(angle), scale*sin(angle)))
    return tuple(values)


def gain(frame, rise, midpoint):
    u = frame/PER_MS-midpoint
    loss = max(u, 0)
    if rise and abs(u) < HALF:
        loss = (u+HALF)**2/(4*HALF)
    return float(NOMINAL)**(loss*PER_MS/STRIDE)


def row(frame, rise, midpoint):
    a, b, c, d, e, f, g, h = free(frame)
    q = gain(frame, rise, midpoint)
    return (a*q, b*q, c, d, e*q, f*q, g, h)


def fit(rows, y):
    cols = tuple(zip(*rows))
    inv = duals(cols)
    c = tuple(dot(v, y) for v in inv)
    residual = norm([v-dot(x, c) for x, v in zip(rows, y)])
    return c, residual, inv


def anchor():
    """Propose a reference using only the original signed counts."""
    y = readings(2)

    def trial(ms):
        return fit([row(i, False, ms) for i in OLD], y)[1]

    guess = min(range(MIN_MS, MAX_MS+1), key=trial)
    c, _, _ = fit([row(i, False, guess) for i in OLD], y)
    window = range((guess-HALF)*PER_MS, (guess+HALF)*PER_MS+1)

    def contrast(i):
        return abs(dot(row(i, False, guess), c)-dot(row(i, True, guess), c))

    return guess, max((i for i in window if i not in OLD), key=contrast)


@lru_cache(maxsize=1)
def early_fit():
    """The first 36 measurements precede every press under consideration."""
    frames = tuple(i for i in OLD if i/PER_MS <= MIN_MS-HALF)
    return fit([free(i) for i in frames], readings(2)[:len(frames)])


@lru_cache(maxsize=8192)
def free_bounds(i):
    """Enclose the signed contribution of A before any extra damping."""
    c, _, inv = early_fit()
    a, b, _, _, e, f, _, _ = free(i)
    v = (a, b, 0, 0, e, f, 0, 0)
    mid = dot(v, c)
    radius = BUDGET*norm(combine(inv, v))
    return mid-radius, mid+radius


@lru_cache(maxsize=1)
def limits():
    """Maximum magnitude of A alone before adding any extra damping."""
    return {i: max(map(abs, free_bounds(i))) for i in (*OLD, *FRAMES)}


def movement(i, rise, lo, hi):
    """Pointwise prediction change from the middle of a whole time cell."""
    q = gain(i, rise, (lo+hi)/2)
    return limits()[i]*max(q-gain(i, rise, lo), gain(i, rise, hi)-q)


def coordinates(inv):
    """Represent the eight duals in an orthonormal basis of their span."""
    basis, out = [], []
    for v in inv:
        a = [dot(v, q) for q in basis]
        diff = [x-y for x, y in zip(v, combine(basis, a))] if a else v
        size = norm(diff)
        basis.append(tuple(x/size for x in diff))
        out.append((*a, size, *([0.]*(7-len(a)))))
    return tuple(out)


@dataclass(frozen=True)
class Cell:
    tick: int
    rise: bool
    intervals: tuple


def centre(rise, lo, hi, y):
    """Enlarge the original allowance to cover all fits in [lo, hi]."""
    change = norm([movement(i, rise, lo, hi) for i in OLD])
    rows = [row(i, rise, (lo+hi)/2) for i in OLD]
    c, residual, inv = fit(rows, y)
    budget = BUDGET+change
    if residual > budget:
        return None
    return c, sqrt(budget**2-residual**2), inv


def bounds(rise, tick, y):
    lo, hi = tick/TICKS, (tick+1)/TICKS
    sol = centre(rise, lo, hi, y)
    if sol is None:
        return None
    c, radius, inv = sol
    basis = coordinates(inv)
    x = [row(i, rise, (lo+hi)/2) for i in FRAMES]
    means = [dot(v, c) for v in x]
    vectors = [combine(basis, v) for v in x]
    change = [movement(i, rise, lo, hi) for i in FRAMES]

    def difference(i, j):
        value = means[j]-means[i]
        error = change[i]+change[j]+radius*norm([b-a for a, b in zip(vectors[i], vectors[j])])
        return ((value-error)/2, (value+error)/2)

    return Cell(tick, rise, tuple(difference(*pair) for pair in PAIRS))


def cover():
    """Cover both continuous ranges, pruning whole milliseconds first."""
    y = readings(2)
    for rise in (False, True):
        for ms in range(MIN_MS, MAX_MS):
            if centre(rise, ms, ms+1, y) is not None:
                for tick in range(ms*TICKS, (ms+1)*TICKS):
                    cell = bounds(rise, tick, y)
                    if cell is not None:
                        yield cell


def timing_gap(cells, width):
    """Check any two cells spanning more than width ms, across both laws."""
    skip = round(width*TICKS)
    if skip <= 0 or skip != width*TICKS:
        raise ValueError("choose a positive width in whole ticks")
    ordered = sorted(cells, key=lambda c: c.tick)
    # For each nine-cycle difference keep the smallest possible value
    # over all cells sufficiently far to the right of this one.
    worst, index = inf, len(ordered)
    later = [inf]*LONG
    for left in reversed(ordered):
        while index and ordered[index-1].tick >= left.tick+skip:
            index -= 1
            later = [min(v, lo) for v, (lo, _) in zip(later, ordered[index].intervals)]
        worst = min(worst, max(v-hi for v, (_, hi) in zip(later, left.intervals)))
    return worst


def report(rise, frames):
    start = int(rise)*(LENGTH+RATE//5)
    return samples("03-press.wav", (start+i for i in frames))


def cross(cells):
    """Compare step and rise cells inside the 3.5 ms timing bound.

    Return a lower bound on the best separating gap and an upper bound
    on step time minus rise midpoint among pairs with no gap above 20.
    The latter is a signed difference, needed for dating first touch.
    """
    steps = {c.tick: c.intervals for c in cells if not c.rise}
    reach = round(3.5*TICKS)
    worst, latest = inf, -inf
    for c in cells:
        if not c.rise:
            continue
        for i in range(c.tick-reach, c.tick+reach+1):
            if i not in steps:
                continue
            gap = -inf
            for (a, b), (d, e) in zip(steps[i], c.intervals):
                gap = max(gap, a-e, d-b)
                if gap > 20:
                    break
            worst = min(worst, gap)
            if gap <= 20:
                latest = max(latest, (i+1-c.tick)/TICKS)
    return worst, latest


def retain(cells, values, noise):
    """Keep possible cells given signed counts keyed by selected frame.

    Any violated contrast rules a cell out. The remaining cells enclose
    the answers, and some of them may still be infeasible.
    """
    if (not set(values).issubset(FRAMES) or not isfinite(noise) or noise < 0
            or not all(map(isfinite, values.values()))):
        raise ValueError("check frames, readings and error allowance")
    scores = []
    for n, (i, j) in enumerate(PAIRS):
        if FRAMES[i] in values and FRAMES[j] in values:
            scores.append((n, (values[FRAMES[j]]-values[FRAMES[i]])/2))
    return [c for c in cells if all(c.intervals[n][0]-noise <= v <= c.intervals[n][1]+noise
                                    for n, v in scores)]


def extent(cells, first=False):
    """Enclosing interval in ms for the midpoint or first touch."""
    ticks = [c.tick-(HALF*TICKS if first and c.rise else 0) for c in cells]
    if not ticks:
        raise ValueError("no compatible time cells")
    return min(ticks)/TICKS, (max(ticks)+1)/TICKS


def spans(cells, rise):
    """Consecutive runs of surviving midpoint cells for the diagram."""
    ticks = sorted(c.tick for c in cells if c.rise == rise)
    ranges = []
    for _, group in groupby(enumerate(ticks), key=lambda item: item[1]-item[0]):
        run = [tick for _, tick in group]
        ranges.append((run[0]/TICKS, (run[-1]+1)/TICKS))
    return ranges


def pair_fits():
    """Step fits to each pair of the three gradual-press observations."""
    y = readings(2)
    a, b, c = EXAMPLE
    for first, last, t in ((a, b, 972.5), (a, c, 975.), (b, c, 977.5)):
        x = [row(i, False, t) for i in OLD]
        est, _, inv = fit(x, y)
        z = [row(i, False, t) for i in (first, last)]
        new = report(True, (first, last))
        # Move the least squares fit to meet the first reading exactly.
        v = combine(inv, z[0])
        scale = (new[0]-dot(z[0], est))/dot(v, v)
        alt = [u+scale*dot(basis, v) for u, basis in zip(est, inv)]
        rms = norm([dot(r, alt)-w for r, w in zip(x, y)])/7
        error = max(abs(dot(r, alt)-w) for r, w in zip(z, new))
        yield first, last, t, rms, error


def rivals():
    """Two fits sharing a possible report on all 36,000 frames."""
    def predict(i, rise):
        return dot(row(i, rise, 978), RIVALS[rise])

    rms = tuple(norm([predict(i, r)-y for i, y in zip(OLD, readings(2))])/7
                for r in (False, True))
    gap = max(abs(predict(i, False)-predict(i, True)) for i in range(LENGTH))
    return rms, gap


def main():
    cells = list(cover())
    print("Reference from the 49 counts", anchor())
    print("Frames", FRAMES)
    for r in (False, True):
        for frames, noise in ((EXAMPLE, 10), (FRAMES, 10), (FRAMES, 7)):
            values = dict(zip(frames, report(r, frames)))
            subset = retain(cells, values, noise)
            print("Step" if not r else "Rise", len(values), "error", noise,
                  "remaining laws", {"rise" if c.rise else "step" for c in subset},
                  "midpoint", extent(subset), "first touch", extent(subset, True))
    for pair in pair_fits():
        print("Step fitting two readings from the rise", pair)
    print("Rivals at 978 ms, old RMS and largest difference", rivals())
    print("Time cells", len(cells))
    for width in (2.7, 3.5):
        print("Timing gap over", width, "ms", timing_gap(cells, width))
    print("Nearby laws, gap and latest step minus rise midpoint", cross(cells))


if __name__ == "__main__":
    main()

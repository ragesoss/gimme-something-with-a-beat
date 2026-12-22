# SPDX-License-Identifier: GPL-3.0-only
"""Sensitivity to independent tuning errors in Study 3e."""

from functools import lru_cache
from math import cos, hypot, sin, sqrt, tau

from contact import RATE, MODES, RMS, COUNT, readings
from dominance import dot, norm, combine, duals
from phase import OLD, NEW, PAIR, FIVE, row

TARGET = RMS*sqrt(COUNT)
SLIGHT = {23395: 499825, 23177: -500175}
# Four 440 Hz cycles last 218 + 2/11 frames. Interpolate the earlier reading.
THREE = {23395: 11, 23177: -9, 23176: -2}
PIVOT = 0.5  # seconds, an arbitrary phase origin for the frequency shifts
NOISE = 10
INNER = (0.012, 0.027)
WIDE = 1.28
# Half-widths in Hz, contrast and threshold. Normalise by absolute weight.
RULES = (
    (0.00317, PAIR, -54.5),
    (0.00548, PAIR, -54.6373),
    (0.00549, SLIGHT, -55.46867),
    (0.02159, FIVE, 0.96094),
    (0.027, THREE, -531/22),
)


def omega(frame, harmonic):
    return tau*harmonic*(frame/RATE-PIVOT)


@lru_cache(maxsize=2048)
def block(rise, side, offset, frames):
    """Two cosine/sine pairs on one string and their tuning derivatives."""
    values = []
    for j in (side, side+2):
        h = MODES[j][0]
        pair = []
        for frame in frames:
            x, y = row(frame, rise)[2*j:2*j+2]
            u = omega(frame, h)
            c, s = cos(u*offset), sin(u*offset)
            a, b = x*c-y*s, y*c+x*s
            pair.append((a, b, -u*b, u*a, u*u*hypot(x, y)))
        values.append(tuple(zip(*pair)))
    return tuple(values)


def design(rise, offsets, frames):
    """Column order A1, A2, B1, B2. A separate tuning for each string."""
    return block(rise, 0, offsets[0], frames)+block(rise, 1, offsets[1], frames)


def cols(pairs):
    return tuple(col for pair in pairs for col in pair[:2])


def scaled(weights, rise):
    total = sum(map(abs, weights.values()))
    return tuple((1-2*rise)*w/total for w in weights.values())


def loss_bound(rise, offsets, half, weights, cut, y):
    """Lower bound on the penalised squared residual over one square.

    The sign is chosen so that z.c > cut is desired for either law.
    With no weights the test simply rules out old-data fits.
    See the derivation in studies/03e-detuning.md.
    """
    old = design(rise, offsets, OLD)
    x = cols(old)
    inv = duals(x)
    # The Frobenius norm of the tuning derivative bounds each column
    # pair's change, independently of where the oscillation starts.
    speeds = [hypot(norm(a), norm(b)) for _, _, a, b, _ in old]
    gap = 1/sqrt(sum(dot(a, a) for a in inv))-half*norm(speeds)
    if gap <= 0:
        return float('-inf')
    c = tuple(dot(a, y) for a in inv)
    r = tuple(a-b for a, b in zip(combine(x, c), y))
    lam = 0.
    # Far from feasibility use the residual alone. Otherwise choose the
    # multiplier that maximises the centre's unconstrained minimum.
    if weights and norm(r) <= 2*TARGET:
        new = design(rise, offsets, tuple(weights))
        w = scaled(weights, rise)
        z = tuple(dot(a, w) for a in cols(new))
        v = combine(inv, z)
        if dot(z, c) > cut:
            lam = (dot(z, c)-cut)/dot(v, v)
            c = tuple(a-lam*dot(b, v) for a, b in zip(c, inv))
            r = tuple(a-b for a, b in zip(combine(x, c), y))
    base = dot(r, r)-TARGET**2
    if lam:
        base += 2*lam*(dot(z, c)-cut)
    if base <= 0:
        return float("-inf")
    # In exact arithmetic the stationarity residual vanishes.
    stationarity = norm([dot(a, r)+(lam*z[j] if lam else 0) for j, a in enumerate(x)])
    change = remainder = gradient = first = 0.
    for j, pair in enumerate(old):
        level = hypot(*c[2*j:2*j+2])
        change += half*level*speeds[j]
        u, v = dot(pair[2], r), dot(pair[3], r)
        second = dot(pair[4], map(abs, r))
        if lam:
            u += lam*dot(new[j][2], w)
            v += lam*dot(new[j][3], w)
            second += lam*dot(new[j][4], map(abs, w))
        radius = half**2*second/2
        remainder += radius*level
        first += u*c[2*j]+v*c[2*j+1]
        gradient += (half*hypot(u, v)+radius)**2
        if j%2:  # both orders on one string move together
            remainder += half*abs(first)
            first = 0.
    err = (sqrt(gradient)+stationarity)/gap
    return base-2*remainder-err*(err+2*change)


def cover(rise, size, weights=None, threshold=0., depth=24):
    """Return the number of squares visited and deepest split, or fail.

    With weights, prove a score decision on all old-data fits in the box.
    Without them, exclude fits outside the small inner rectangle.
    """
    if size < 0 or (weights is not None and not any(weights.values())):
        raise ValueError("choose a nonnegative half-width and a nonempty score")
    y = readings(2)
    cut = (1-2*rise)*threshold+NOISE
    stack = [(0., 0., size, 0)]
    count = deepest = 0
    while stack:
        a, b, h, k = stack.pop()
        count += 1
        deepest = max(k, deepest)
        if not weights and abs(a)+h <= INNER[0] and abs(b)+h <= INNER[1]:
            continue
        bound = loss_bound(rise, (a, b), h, weights, cut, y)
        if bound > 1e-6:
            continue
        if k >= depth:
            raise ValueError(f"unresolved square at ({a}, {b}), half-width {h}")
        stack.extend((a+da, b+db, h/2, k+1)
                     for da in (-h/2, h/2) for db in (-h/2, h/2))
    return count, deepest


NOMINAL_PAIR = ((0., 0.), (0., 0.))
ADVERSE = ((0.00028, -0.00550), (0.00269, -0.00550))
SHARED = ((0.00120, -0.00600),)*2
# First observations used in the two constructions. All other first
# observations are the midpoint of the two least-squares predictions.
REPLIES = {23177: 2430, 23395: 2320}


def predictions(rise, offsets, frames):
    """Mean and support vectors for an old-data fit at fixed tuning.

    For any weights the prediction radius is the length of the same
    weighted sum of the vectors. Store eight coordinates instead of 49.
    """
    x = cols(design(rise, offsets, OLD))
    inv = duals(x)
    y = readings(2)
    c = tuple(dot(w, y) for w in inv)
    r = tuple(a-b for a, b in zip(combine(x, c), y))
    if norm(r) > TARGET:
        raise ValueError("tuning excluded by original readings")
    rho = sqrt(max(0., TARGET**2-dot(r, r)))
    # Cholesky of inverse Gram via a second orthogonalisation of inv.
    basis, factors = [], []
    for v in inv:
        a = [dot(q, v) for q in basis]
        rest = tuple(i-j for i, j in zip(v, combine(basis, a))) if a else v
        n = norm(rest)
        basis.append(tuple(i/n for i in rest))
        factors.append(tuple(rho*t for t in a+[n]+[0.]*(7-len(a))))
    z = cols(design(rise, offsets, frames))
    return {i: (dot(c, v), combine(factors, v)) for i, v in zip(frames, zip(*z))}


def interval(rise, offsets, weights):
    fits = predictions(rise, offsets, tuple(weights))
    w = scaled(weights, False)
    mid = dot([m for m, _ in fits.values()], w)
    radius = norm(combine([v for _, v in fits.values()], w))
    return mid-radius, mid+radius


def condition(first, answer):
    """Slice the unit ball with the first reading's slab."""
    centre, vector = first
    width = norm(vector)
    if not width:
        if abs(answer-centre) > NOISE:
            raise ValueError("first observation is inconsistent")
        return vector, -1., 1.
    low = max(-1., (answer-centre-NOISE)/width)
    high = min(1., (answer-centre+NOISE)/width)
    if low > high:
        raise ValueError("first observation is inconsistent")
    return tuple(a/width for a in vector), low, high


def after(slab, second):
    """Range of the second report including its own bounded error."""
    axis, low, high = slab
    centre, vector = second
    along = dot(axis, vector)
    length = norm(vector)
    if not length:
        return centre-NOISE, centre+NOISE
    across = sqrt(max(0., length*length-along*along))

    def limit(sign):
        x = min(high, max(low, sign*along/length))
        return centre+x*along+sign*(NOISE+across*sqrt(1-x*x))

    return limit(-1), limit(1)


def replies(tunings, special):
    """Test all ordered choices against one first reply per frame.

    A positive overlap supplies a possible second reading for both laws.
    A negative value means this particular first reply failed to hide
    the answer, so establishing a working pair needs a separate test.
    """
    step, rise = [predictions(r, t, NEW) for r, t in enumerate(tunings)]
    for i in NEW:
        y = special.get(i, (step[i][0]+rise[i][0])/2)
        s, r = condition(step[i], y), condition(rise[i], y)
        for j in NEW:
            if i != j:
                a, b = after(s, step[j])
                c, d = after(r, rise[j])
                yield min(b, d)-max(a, c), i, j


def main():
    for size, weights, threshold in RULES:
        print(f"±{size} Hz, {weights}, threshold {threshold:.7f}")
        for r in (False, True):
            print("  rise" if r else "  step", cover(r, size, weights, threshold))
    for r in (False, True):
        print("Old readings alone, exclude outside", INNER, "from ±", WIDE,
              "rise" if r else "step", cover(r, WIDE))
    print("Nominal candidates after first replies:",
          sorted({tuple(sorted((i, j))) for gap, i, j in replies(NOMINAL_PAIR, {}) if gap <= 0}))
    for tunings in (ADVERSE, SHARED):
        print("Minimum overlap, first and second frame:", min(replies(tunings, REPLIES)))
    print("Original threshold, possible step at ±0.00318 Hz:",
          interval(False, (0.00036, -0.00318), PAIR)[0]-NOISE)
    for w, step, rise in ((PAIR, (0.00028, -0.00549), (0.00269, -0.00549)),
                          (FIVE, (0.00426, -0.02160), (0.00659, 0.00069))):
        print(w, "gap at two feasible tunings:",
              interval(False, step, w)[0]-interval(True, rise, w)[1])


if __name__ == "__main__":
    main()

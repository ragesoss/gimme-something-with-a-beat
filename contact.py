# SPDX-License-Identifier: GPL-3.0-only
"""Continuous damper contact from sparse real samples. See studies/03c-contact.md.

Only the sample counts enter the fit. All sign decisions use integers and
fractions. The two unknown coordinates are the first post-contact attenuation
v and the subsequent per-step multiplier q.
"""

from fractions import Fraction as Q
from functools import lru_cache
from math import comb, cos, factorial, log, log1p, sqrt, tau
from pathlib import Path
import struct
import wave

RATE = 24_000
STRIDE = 500
FIRST = 1200
COUNT = 49
GAPS = range(36, 48)  # 800 to 1050 ms
SLOW, FAST = Q(4, 5), Q(1, 2)
NOMINAL = Q(2, 3)
RMS = 25
# Harmonic order, string, free amplitude multiplier per hop.
MODES = ((1, "A", Q(23, 25)), (1, "B", Q(49, 50)),
         (2, "A", Q(24, 25)), (2, "B", Q(99, 100)))


def readings(clip):
    """Read the same 49 unfaded instants in any one of the three mixtures."""
    if clip not in (1, 2, 3):
        raise ValueError("choose clip 1, 2 or 3")
    with wave.open(str(Path(__file__).parent/"audio"/"03-contact.wav"), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, RATE):
            raise ValueError("expected mono 16-bit PCM at 24 kHz")
        start = (clip-1)*(3*RATE//2+RATE//5) + FIRST
        values = []
        for k in range(COUNT):
            f.setpos(start+STRIDE*k)
            values.append(struct.unpack("<h", f.readframes(1))[0])
        return tuple(values)


def design(modes):
    """Integer columns proportional to the real and imaginary quadratures."""
    cosine = (2, 1, -1, -2, -1, 1)
    sine = (0, 1, 1, 0, -1, -1)
    return tuple(tuple(r.numerator**k * r.denominator**(COUNT-1-k) * row[h*k % 6]
                       for h, _, r in modes for row in (cosine, sine))
                 for k in range(COUNT))


def det(matrix):
    """Bareiss elimination for a symmetric matrix with positive leading pivots."""
    m = [list(row) for row in matrix]
    previous = 1
    for j in range(len(m)-1):
        pivot = m[j][j]
        if pivot <= 0:
            raise ValueError("rank needs a separate check")
        for i in range(j+1, len(m)):
            for k in range(i, len(m)):
                m[i][k], rem = divmod(m[i][k]*pivot-m[j][i]*m[j][k], previous)
                if rem:
                    raise ArithmeticError("expected exact integer elimination")
        previous = pivot
    return m[-1][-1]


def gram(rows):
    cols = list(zip(*rows))
    return [[sum(x*y for x, y in zip(a, b)) for b in cols] for a in cols]


def ringing(samples, modes):
    """Exact minimum squared RMS with no intervention, by a Schur complement."""
    rows = [a+(v,) for a, v in zip(design(modes), samples)]
    g = gram(rows)
    return Q(det(g), len(rows)*det([row[:-1] for row in g[:-1]]))


def polynomial(values):
    """Power coefficients from samples at 0,...,d, scaled by d!."""
    n = len(values)-1
    out = [0]*(n+1)
    base = [1]
    for j in range(n+1):
        a = values[0]*(factorial(n)//factorial(j))
        for i, v in enumerate(base):
            out[i] += a*v
        base = [p-j*q for p, q in zip([0]+base, base+[0])]
        values = [b-a for a, b in zip(values, values[1:])]
    return tuple(out)


def bernstein(power, lo, hi):
    """Bernstein coefficients on [lo,hi], with one common positive scale."""
    n = len(power)-1
    den = lo.denominator*hi.denominator
    start, span = int(den*lo), int(den*(hi-lo))
    # Expand the power basis in x = (v-lo)/(hi-lo).
    scaled = [v*den**(n-j) for j, v in enumerate(power)]
    coeff = [span**k * sum(comb(j, k)*start**(j-k)*scaled[j] for j in range(k, n+1))
             for k in range(n+1)]
    # x^k has Bernstein coefficients binom(i,k)/binom(n,k).
    weights = [v*factorial(k)*factorial(n-k) for k, v in enumerate(coeff)]
    return tuple(sum(comb(i, k)*weights[k] for k in range(i+1)) for i in range(n+1))


def halves(row):
    """Midpoint subdivision by de Casteljau, retaining integer scale."""
    left, right = [], []
    while row:
        left.append(row[0] << (len(row)-1))
        right.append(row[-1] << (len(row)-1))
        row = tuple(a+b for a, b in zip(row, row[1:]))
    return tuple(left), tuple(reversed(right))


def at(power, x):
    """Integer with the sign of a power series evaluated at the rational x."""
    a, b = x.numerator, x.denominator
    return sum(v*a**i*b**(len(power)-1-i) for i, v in enumerate(power))


def table(samples, modes, who, gap, rms=RMS):
    """Return the determinant polynomial in q and v.

    Row i of the result multiplies q**i. Column j multiplies v**j. The
    common scaling factor is positive and irrelevant for sign decisions.
    """
    if len(samples) != COUNT or gap not in GAPS or who not in ("A", "B"):
        raise ValueError("check number of observations, string and contact window")
    if not isinstance(rms, int) or rms < 0 or any(not isinstance(v, int) for v in samples):
        raise ValueError("the exact polynomial uses integer counts and RMS")
    rows = [a+(v,) for a, v in zip(design(modes), samples)]
    before, after = rows[:gap+1], rows[gap+1:]
    active = [int(s == who) for _, s, _ in modes for _ in range(2)]+[0]
    m = len(after)
    d = min(sum(active), m)
    # In each minor a moving column takes a distinct post-contact
    # row or a pre-contact row. Sum the largest d exponents, then double.
    degree_q = d*(2*m-d-1)
    base = gram(before)
    if det([row[:-1] for row in base[:-1]]) <= 0:
        raise ValueError("insufficient independent samples before contact")
    base[-1][-1] -= len(samples)*rms*rms
    factors = [[a+b for b in active] for a in active]
    result = []
    for q in range(degree_q+1):
        tail = gram([[x*(q**j if moving else 1)
                      for x, moving in zip(row, active)] for j, row in enumerate(after)])
        values = []
        for v in range(2*d+1):
            matrix = [[x+y*v**k for x, y, k in zip(r, s, powers)]
                      for r, s, powers in zip(base, tail, factors)]
            values.append(det(matrix))
        result.append(polynomial(values))
    return tuple(zip(*(polynomial(column) for column in zip(*result))))


@lru_cache(maxsize=80)
def surface(clip, who, gap):
    modes = MODES[:2] if clip == 1 else MODES
    return table(readings(clip), modes, who, gap)


def slice_at(surface, q):
    return tuple(at(column, q) for column in zip(*surface))


def net(surface, lo, hi):
    """Rows are v controls, columns are q controls over the outer rectangle."""
    by_q = [bernstein(row, lo, Q(1)) for row in surface]
    return tuple(bernstein(col, lo, hi) for col in zip(*by_q))


def join(pieces):
    """Union of closed intervals. Retain any genuine gaps."""
    result = []
    for lo, hi in sorted(pieces):
        if lo > hi:
            continue
        if result and lo <= result[-1][1]:
            result[-1] = result[-1][0], max(hi, result[-1][1])
        else:
            result.append((lo, hi))
    return tuple(result)


def feasible(p, lo, hi, depth=18):
    """Certified inner cover of p(v) <= 0 in Bernstein form."""
    if max(p) <= 0:
        yield lo, hi
    elif min(p) <= 0 and depth:
        left, right = halves(p)
        mid = (lo+hi)/2
        yield from feasible(left, lo, mid, depth-1)
        yield from feasible(right, mid, hi, depth-1)


def compare_time(gap, q, v, tick):
    """Sign of (contact time - tick) in tenths of a millisecond.

    Only called on physical points q <= v <= 1. Compare powers instead
    of trusting floating point logs near the requested boundary.
    """
    remaining = gap+1-Q((tick-500)*48, 10_000)
    if remaining < 0:
        return -1
    if remaining > 1:
        return 1
    a, b = remaining.numerator, remaining.denominator
    x = v.numerator**b*q.denominator**a
    y = v.denominator**b*q.numerator**a
    return (x > y) - (x < y)


def tick_at(gap, q, v, upward):
    tick = round(500+(gap+1-log(v)/log(q))*10_000/48)
    # The logarithm only proposes a tick. Verify both inequalities exactly.
    while compare_time(gap, q, v, tick) < 0:
        tick -= 1
    while compare_time(gap, q, v, tick+1) >= 0:
        tick += 1
    return tick + int(upward and compare_time(gap, q, v, tick) > 0)


def inner(clip, who, q):
    """Inward-rounded time intervals every point of which fits at rate q."""
    cells = []
    for gap in GAPS:
        poly = slice_at(surface(clip, who, gap), q)
        p = bernstein(poly, q, Q(1))
        for a, b in join(feasible(p, q, Q(1))):
            # Join in gap coordinates before rounding to the time grid.
            cells.append((gap+(a-q)/(1-q), gap+(b-q)/(1-q)))

    def clock(x, upward):
        gap = min(int(x), GAPS[-1])
        return tick_at(gap, q, q+(x-gap)*(1-q), upward)

    return join((clock(a, True), clock(b, False)) for a, b in join(cells))


def transpose(grid):
    return tuple(zip(*grid))


def divide(grid, along_q):
    if not along_q:
        grid = transpose(grid)
    left, right = zip(*(halves(row) for row in grid))
    return (left, right) if along_q else (transpose(left), transpose(right))


class Unresolved(ValueError):
    """A region of the parameter space is still unaccounted for."""


def verify(grid, gap, qa, qb, va, vb, allowed, depth=0):
    """Prove there is no fit outside allowed, including between rates.

    The net lives on a rectangle in (q,v). Only q <= v is physical.
    Contact time increases with v and decreases with q.
    """
    if vb < qa or all(min(row) > 0 for row in grid):
        return
    if any(compare_time(gap, qb, max(va, qb), lo) >= 0 and
           compare_time(gap, qa, vb, hi) <= 0 for lo, hi in allowed):
        return
    if depth >= 50 or (va >= qb and all(max(row) <= 0 for row in grid)
                       and not allowed):
        raise Unresolved(f"uncovered region in gap {gap}")
    if qb-qa > vb-va:
        left, right = divide(grid, True)
        mid = (qa+qb)/2
        verify(left, gap, qa, mid, va, vb, allowed, depth+1)
        verify(right, gap, mid, qb, va, vb, allowed, depth+1)
    else:
        left, right = divide(grid, False)
        mid = (va+vb)/2
        verify(left, gap, qa, qb, va, mid, allowed, depth+1)
        verify(right, gap, qa, qb, mid, vb, allowed, depth+1)


def calibration_counts():
    """Three samples, 62.5 ms apart, from a fourth independent gesture."""
    with wave.open(str(Path(__file__).parent/"audio"/"03-contact.wav"), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, RATE):
            raise ValueError("expected mono 16-bit PCM at 24 kHz")
        start = 3*(3*RATE//2+RATE//5)
        values = []
        for k in (6, 9, 12):
            f.setpos(start+FIRST+k*STRIDE)
            values.append(struct.unpack("<h", f.readframes(1))[0])
    return tuple(values)


def calibration(counts, rms=RMS):
    """Enclose both roots to a millionth in q. The inequality is quadratic
    in z=(r_A q)^3. A negative point between two positive ones suffices.
    """
    ra, b = MODES[0][2], MODES[1][2]**3

    def fits(q):
        z = (ra*q)**3
        w = (b*z, b+z, 1)
        return sum(x*y for x, y in zip(counts, w))**2 <= 3*rms**2*sum(x*x for x in w)

    if len(counts) != 3 or fits(FAST) or fits(SLOW) or not fits((FAST+SLOW)/2):
        raise Unresolved("need two bracketed crossings for this calibration")

    def edge(lo, hi, rising):
        while hi-lo > 1:
            mid = (lo+hi)//2
            if fits(Q(mid, 10**6)) == rising:
                hi = mid
            else:
                lo = mid
        return Q(lo, 10**6), Q(hi, 10**6)

    left, a = edge(500000, 650000, True)
    b0, right = edge(650000, 800000, False)
    return (a, b0), (left, right)


def windows(clip, who, fixed=None, *, drift=None):
    """Enclose the complete feasible set in tenths of a millisecond.

    With drift, enlarge the rate interval obtained from clip 4. A few
    feasible slices supply the inner intervals. Check the entire continuous
    rectangle against the enlarged intervals before returning either set.
    """
    if fixed is not None and drift is not None:
        raise ValueError("use either a fixed rate or the fourth clip")
    if fixed is not None:
        if not FAST <= fixed <= SLOW:
            raise ValueError("rate outside the original range")
        lo = hi = Q(fixed)
        rates = (lo,)
    elif drift is None:
        lo, hi = FAST, SLOW
        rates = (lo, NOMINAL, hi)
    else:
        if drift < 0:
            raise ValueError("drift must be nonnegative")
        (a, b), (lo, hi) = calibration(calibration_counts())
        lo, hi = max(FAST, lo-Q(drift)), min(SLOW, hi+Q(drift))
        rates = (max(FAST, a-Q(drift)), (a+b)/2, min(SLOW, b+Q(drift)))
    inside = join(piece for q in rates for piece in inner(clip, who, q))
    outside = join((max(8000, a-1), min(10500, b+1)) for a, b in inside)
    for gap in GAPS:
        p = surface(clip, who, gap)
        if fixed is None:
            verify(net(p, lo, hi), gap, lo, hi, lo, Q(1), outside)
        else:
            row = bernstein(slice_at(p, lo), lo, Q(1))
            verify(tuple((x,) for x in row), gap, lo, hi, lo, Q(1), outside)
    return inside, outside


def timing(result):
    """Outer midpoint and lower and upper minimax risks in ms, conditional on contact."""
    inner_set, outer_set = result
    if not inner_set:
        raise Unresolved("no feasible contact witness")
    low, high = outer_set[0][0], outer_set[-1][1]
    return (Q(low+high, 20), Q(inner_set[-1][1]-inner_set[0][0], 20),
            Q(high-low, 20))


def ramp_exponent(elapsed, width):
    """Accumulated fraction of full damping, in hops, for a linear rise."""
    if elapsed <= 0:
        return Q(0)
    if elapsed < width:
        return elapsed**2/(2*width)
    return elapsed-width/2


def ramp_witness():
    """One feasible gradual touch in clip 2. Return time in ms, q and mean square.

    The first sample after touch is 0.24 hops into a 0.96-hop ramp.
    All exponents are multiples of 1/100, including 0.03 at this sample.
    The integer coefficients multiply the two scaled quadratures in design.
    """
    start = 43-Q(24, 100)
    base = Q(275, 276)
    coeff = (3272, -32, 1275, -663, 724, -4457, 1007, 295)
    columns = [mode for mode in MODES for _ in range(2)]
    total = 0
    for k, (row, y) in enumerate(zip(design(MODES), readings(2))):
        power = 100*ramp_exponent(k-start, Q(96, 100))
        if power.denominator != 1:
            raise ArithmeticError("expected an integer power")
        attenuation = base**int(power)
        x = sum(Q(c*a, r.denominator**(COUNT-1))*(attenuation if s == "A" else 1)
                for c, a, (_, s, r) in zip(coeff, row, columns))
        total += (x-y)**2
    return 50+1000*start/48, base**100, total/COUNT


def probe_frames():
    """Frame, offset in steps and freely ringing A over the widest press.

    This separate design example is given clip 2's levels and phases.
    Only A changes. B cancels before rounding. No fit uses these values.
    """
    centre, half = RATE*975//1000, RATE//100
    for frame in range(centre-half, centre+half+1):
        t = frame/RATE
        a = (8000*0.92**(frame/STRIDE)*cos(tau*440*t)
             + 6000*0.96**(frame/STRIDE)*cos(tau*880*t+1.3))
        yield frame, Q(frame-centre, STRIDE), a


def probe_gaps(width_ms=20):
    """Step minus linear rise at each frame, both centred on 975 ms."""
    if not 0 < width_ms <= 20:
        raise ValueError("choose a press lasting more than 0 and at most 20 ms")
    width = Q(width_ms)*RATE/(1000*STRIDE)
    gaps = {}
    for frame, u, a in probe_frames():
        loss = ramp_exponent(u+width/2, width)
        gaps[frame] = a*(float(NOMINAL)**max(0, u) - float(NOMINAL)**loss)
    return gaps


def probe_limit(error):
    """Numerical threshold in ms and frame, or None if no rise up to 20 ms
    can be separated from the step. Equality still permits a shared reading.
    """
    if error < 0:
        raise ValueError("a measurement error bound must be nonnegative")
    q = float(NOMINAL)
    candidates = []
    for frame, u, a in probe_frames():
        amplitude = abs(a)*q**max(0, u)
        if amplitude <= 2*error:
            continue
        e = log1p(-2*error/amplitude)/log(q)
        d = float(abs(u))
        width = 2*d+4*e+4*sqrt(e*(e+d))
        ms = width*STRIDE*1000/RATE
        if ms < 20:
            candidates.append((ms, frame))
    return min(candidates, default=None)


def report(label, result):
    inside, outside = result
    print(" ", label, "all fit", [(a/10, b/10) for a, b in inside],
          "ms, none outside", [(a/10, b/10) for a, b in outside])
    if inside:
        middle, low, high = timing(result)
        print("    if that string was stopped, report", float(middle),
              "ms, minimax error in", (float(low), float(high)), "ms")


def main():
    for clip in (1, 2, 3):
        modes = MODES[:2] if clip == 1 else MODES
        error = ringing(readings(clip), modes)
        print(f"Clip {clip}: no contact {sqrt(error):.4f} counts RMS, fits: {error <= RMS**2}")
        for who in ("A", "B"):
            report(who+" fixed", windows(clip, who, NOMINAL))
            report(who+" range", windows(clip, who))
    counts = calibration_counts()
    print("Calibration", counts, "inner and outer q intervals",
          [tuple(map(float, pair)) for pair in calibration(counts)])
    for drift in (Q(0), Q("0.02"), Q("0.03")):
        report(f"Clip 2, A, drift {float(drift)}", windows(2, "A", drift=drift))
    start, q, mse = ramp_witness()
    print(f"Clip 2, A, 20 ms rise from {float(start):.4f} ms, "
          f"q={float(q):.6f}, {sqrt(mse):.4f} counts RMS")
    gaps = probe_gaps()
    best = max(gaps, key=lambda i: abs(gaps[i]))
    print(f"Fixed step versus rise, midpoint gap {abs(gaps[23400]):.3f} counts, "
          f"largest gap {abs(gaps[best]):.3f} at frame {best}")
    limit, frame = probe_limit(20)
    print(f"One reading, 20 counts of error: rise duration threshold "
          f"{limit:.4f} ms at frame {frame}")


if __name__ == "__main__":
    main()

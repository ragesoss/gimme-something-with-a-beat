# SPDX-License-Identifier: GPL-3.0-only
"""One damper on the moving bridge system. See studies/02c-damper.md.

Read the signed bridge velocity after a change. Leave all eight coordinates
of the state at contact free. Certify fits by witnesses and rule out whole
intervals of viscous coefficients by interpolation and an energy estimate.
The two candidate instruments come from bridge.py. No kick enters the fit.
"""

from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt, sqrt

from bridge import A, B
from transfer import dot, inverse, samples

RATE = 24000
HOP = 2850
LENGTH = 5*RATE//2
COUNT = 12
RMS = 25
LABELS = {letter+" "+name: (model, site)
          for letter, model in (("A", A), ("B", B))
          for site, name in enumerate(("low", "middle", "high", "bridge"))}
RING = "ringing"
LABELS[RING] = (A, 0)  # Both have the same free observation space.
CLIPS = ("A low", "A middle", "A high", "B low", "B middle", "B high", RING)
FIXED = 10**30
PI = Q(3141592653589793238462643383279, FIXED)
SCALE = 10**10
ROUNDING = Q(1, 10**8)  # Frobenius error of the entire observation matrix


def recover(poly):
    """Invert a full monic eighth-degree polynomial, highest power first.

    Exact rational example for three rational held diagonals. Return
    gamma, bridge diagonal and (held diagonal, squared coupling) pairs,
    damped string first. See the study for the real-root version.
    """
    if len(poly) != 9 or poly[0] != 1 or poly[1] <= 0 or poly[-1] <= 0:
        raise ValueError("need a monic polynomial with positive damping and stiffness")
    gamma = Q(poly[1])
    p = tuple(map(Q, poly[::2]))
    r = tuple(Q(v)/gamma for v in poly[1::2])

    def divide(top, bottom):
        # top = (z + shift) bottom - remainder, both inputs monic
        shift = top[1]-bottom[1]
        rem = tuple(a+shift*b-c for a, b, c in
                    zip(bottom[2:]+(0,), bottom[1:], top[2:]))
        return shift, rem

    held, rem = divide(p, r)
    if rem[0] <= 0:
        raise ValueError("missing or invalid coupling")
    u = tuple(v/rem[0] for v in rem)
    beta, v = divide(r, u)
    disc = u[1]**2-4*u[2]
    if disc <= 0:
        raise ValueError("need distinct real partner pitches")
    root = Q(isqrt(disc.numerator), isqrt(disc.denominator))
    if root**2 != disc:
        raise ValueError("this implementation requires rational held diagonals")
    partners = ((u[1]-root)/2, (u[1]+root)/2)
    strings = ((held, rem[0]),) + tuple(
        (k, (v[1]-v[0]*k)/(u[1]-2*k)) for k in partners)
    if any(k <= 0 or g2 <= 0 for k, g2 in strings):
        raise ValueError("need positive held diagonals and couplings")
    return gamma, beta, strings


def readings(clip, before=0):
    """Twelve counts from contact onwards, optionally one earlier count."""
    if not 1 <= clip <= len(CLIPS) or not 0 <= before <= 2*HOP:
        raise ValueError("choose a clip 1–7 and a lookback of 0–5700 frames")
    start = (clip-1)*(LENGTH+RATE//5)+RATE
    offsets = ([-before] if before else []) + [k*HOP for k in range(COUNT)]
    return samples("02-damper.wav", (start+k for k in offsets))


def generator(model, site, gamma):
    """First order matrix in coordinates (2π·440 times displacement, velocity)."""
    if model not in (A, B) or site not in range(4) or not 0 <= gamma <= 12:
        raise ValueError("outside the bridge experiment")
    d, g = (Q(isqrt(x*FIXED**2), FIXED) for x in model)
    m = [[0]*8 for _ in range(8)]
    for i, offset in enumerate((-d, 0, d, 0)):
        m[i][4+i] = 880*PI
        m[4+i][i] = -(880+offset)*PI
    for i in range(3):
        m[7][i] = m[4+i][3] = g*PI
    m[4+site][4+site] = -gamma
    return m


def multiply(a, b, divisor=1):
    """Fixed point matrix product, including one division for Taylor's rule."""
    cols = tuple(zip(*b))
    return tuple(tuple(dot(row, col)//(FIXED*divisor) for col in cols) for row in a)


IDENTITY = tuple(tuple(FIXED*int(i == j) for j in range(8)) for i in range(8))


def transition(model, site, gamma, frames):
    """Scaled exp(generator * frames / RATE). Backward steps only when free."""
    if not -2*HOP <= frames <= HOP or (frames < 0 and gamma):
        raise ValueError("outside the time and damping bounds")
    return exponential(generator(model, site, gamma), frames)


def exponential(matrix, frames, squarings=12):
    """Fixed point exponential. Callers bound step size and propagation error."""
    dt = Q(frames, RATE*2**squarings)
    h = tuple(tuple(round(x*dt*FIXED) for x in row)
              for row in matrix)
    result = IDENTITY
    for k in range(20, 0, -1):
        term = multiply(h, result, k)
        result = tuple(tuple(a+b for a, b in zip(i, t)) for i, t in zip(IDENTITY, term))
    for _ in range(squarings):
        result = multiply(result, result)
    return result


@lru_cache(maxsize=512)
def rows(label, gamma, before=0):
    """Bridge sensor propagated forward from each of eight initial states."""
    if not 0 <= before <= 2*HOP or (label == RING and gamma != 0):
        raise ValueError("check the earlier sample and free motion")
    model, site = LABELS[label]
    step = transition(model, site, gamma, HOP)
    out = [IDENTITY[-1]]
    for _ in range(COUNT-1):
        out.append(multiply((out[-1],), step)[0])
    if before:
        out.insert(0, transition(model, site, 0, -before)[-1])
    return tuple(tuple(x//(FIXED//SCALE) for x in row) for row in out)


def lower(x):
    """Square root rounded down on the SCALE grid."""
    return Q(isqrt(x.numerator*SCALE**2//x.denominator), SCALE)


def upper(x):
    return lower(x)+Q(1, SCALE)


class Observation:
    """Least squares at (a+b)/(2*SCALE), with an operator error bound."""

    def __init__(self, a, b, radius):
        self.radius = radius
        centre = [tuple(i+j for i, j in zip(r, s)) for r, s in zip(a, b)]
        self.columns = tuple(zip(*centre))
        self.inv = inverse([[dot(x, y) for y in self.columns] for x in self.columns])
        trace = sum(row[i] for i, row in enumerate(self.inv))
        self.gain = upper((2*SCALE)**2*trace)

    def fit(self, values):
        """State and squared residual at the centre observation matrix."""
        if len(values) != len(self.columns[0]):
            raise ValueError("check the measurement count")
        rhs = tuple(dot(col, values) for col in self.columns)
        scaled = tuple(dot(row, rhs) for row in self.inv)
        return tuple(2*SCALE*x for x in scaled), dot(values, values)-dot(scaled, rhs)

    def bounds(self, values):
        """Lower error for any strength in the box and upper error of a fit."""
        state, residual2 = self.fit(values)
        size = upper(dot(state, state))
        loss = self.radius*size
        floor = lower(residual2)*(1-self.radius*self.gain)-loss
        return max(0, floor), upper(residual2)+loss


class Interval(Observation):
    """Centre matrix, variation bound and exact least squares for this box."""

    def __init__(self, label, lo, hi, before=0):
        lo, hi = Q(lo), Q(hi)
        if lo > hi or not (4 <= lo <= hi <= 12 or lo == hi == 0):
            raise ValueError("choose free motion or a subinterval of [4,12]")
        a, b = rows(label, lo, before), rows(label, hi, before)
        # Centre = (a+b)/(2*SCALE). Interpolation remainder uses
        # 1.01 sqrt(N) < 4 and the bound on the second derivative.
        diff2 = sum((i-j)**2 for r, s in zip(a, b) for i, j in zip(r, s))
        curve = (hi-lo)**2/(8*lo**2) if hi > lo else 0
        super().__init__(a, b, upper(diff2)/(2*SCALE) + 4*curve + ROUNDING)


def classify(label, records, before=0, rms=RMS):
    """Check a list of observations against one rival, with a free state per clip.

    Accept only witnessed fits at gamma=8 (0 for free motion). All other
    cases require an exclusion over the whole interval. Refuse to guess
    when the bounds overlap. Return the fitting indices and leaf count.
    """
    if not records or len(records[0]) != COUNT+bool(before) or rms < 0:
        raise ValueError("check the measurement block and RMS")
    strength = Q(0 if label == RING else 8)
    fixed = Interval(label, strength, strength, before)
    budget2 = len(records[0])*rms**2
    fits = {i for i, y in enumerate(records) if fixed.bounds(y)[1]**2 <= budget2}

    def exclude(lo, hi, to_check, depth):
        if not to_check:
            return 0
        box = Interval(label, lo, hi, before)
        left = {i for i in to_check if box.bounds(records[i])[0]**2 <= budget2}
        if not left:
            return 1
        if depth == 0 or lo == hi:
            raise ValueError(f"unresolved {label} at {lo} to {hi} for {left}")
        mid = (lo+hi)/2
        return exclude(lo, mid, left, depth-1)+exclude(mid, hi, left, depth-1)

    lo, hi = (0, 0) if label == RING else (4, 12)
    return fits, exclude(Q(lo), Q(hi), set(range(len(records)))-fits, 12)


def main():
    print("Exact inverse", recover((1, 8, 43, 256, 669, 2568, 4467, 8128, 10812)))
    records = [readings(k+1) for k in range(len(CLIPS))]
    for label in LABELS:
        # Even a 13-count fit at 25 RMS must fit its original 12 at 27.
        fits, leaves = classify(label, records, rms=27)
        g = 0 if label == RING else 8
        for i in fits:
            if Interval(label, g, g).bounds(records[i])[1]**2 > COUNT*RMS**2:
                raise ValueError("fit at 27 lacks a witness at 25")
        print(label, "fits clips", sorted(i+1 for i in fits), "leaves", leaves)
    for before in (0, 2*HOP, 2*HOP-1, HOP):
        y = readings(5, before)
        print("Clip 5, frames back", before, y)
        for label in ("B middle", "A bridge"):
            low, high = Interval(label, 8, 8, before).bounds(y)
            allowed = bool(classify(label, [y], before)[0])
            print(label, "allowed", allowed, "at 8/s, RMS",
                  sqrt(low**2/len(y)), sqrt(high**2/len(y)))


if __name__ == "__main__":
    main()

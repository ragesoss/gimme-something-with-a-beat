# SPDX-License-Identifier: GPL-3.0-only
"""Recover four frequency intervals, then test a disputed note. Study 5a.

The decoder receives integer PCM readings. No tuning, mode weights, room
response or strike strengths enter it. Frequencies below are signed offsets
from 440 Hz, in units of 1/10,000 Hz. Amplitudes are in recording counts.
"""

from dataclasses import dataclass
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial
from pathlib import Path
import struct
import wave

AUDIO = Path(__file__).parent / "audio"
RATE = 24_000
HZ = 10_000
HOP = 5850  # 107 and a quarter cycles of A4
CENTRE = 30_000
M = 10_000
EPS = Q(1, 2)
TARGET_HOP = 600  # eleven cycles
PI = Q(3141592653589793, 10**15)
TOL = Q(1, 10**12)


class Unresolved(ValueError):
    """The data or bounds do not support this calculation."""


def samples(name, positions):
    with wave.open(str(AUDIO/name), "rb") as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, RATE):
            raise ValueError("expected mono 16-bit PCM at 24 kHz")
        result = []
        for i in positions:
            wav.setpos(i)
            result.append(struct.unpack("<h", wav.readframes(1))[0])
    return tuple(result)


def takes(numbers=(1, 2, 3, 5), centre=CENTRE):
    """Nine unfaded samples per 3 s note, spaced by 5850 frames."""
    if not RATE//125+4*HOP <= centre < 3*RATE-RATE//125-4*HOP:
        raise ValueError("outside the sustained part")
    return tuple(samples("02-room.wav", ((j-1)*(3*RATE+RATE//5)+centre+k*HOP
                                         for k in range(-4, 5)))
                 for j in numbers)


@lru_cache(maxsize=8192)
def sine(ticks, hop):
    """sin(2π Δf T) to within TOL for either sampler on the ±1 Hz band.

    |angle| < 1.54. Truncate after degree 17, using sin's zero degree-18
    term. The remainder is at most 1.54**19 / 19!, and rounding the answer
    to 13 decimal places costs at most 5e-14. The pi error costs < 1e-15.
    """
    if abs(ticks) > HZ or hop not in (HOP, TARGET_HOP):
        raise ValueError("outside the declared samplers or frequency band")
    a = 2*PI*ticks*hop/(RATE*HZ)
    v = Q(0)
    for k in range(8, -1, -1):
        v = Q((-1)**k, factorial(2*k+1)) + a*a*v
    return round(a*v, 13)


def inverse(rows):
    """Gauss-Jordan inverse over the rationals."""
    n = len(rows)
    a = [[Q(x) for x in row] + [Q(i == j) for j in range(n)]
         for i, row in enumerate(rows)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if a[i][j]), None)
        if pivot is None:
            raise Unresolved("singular sample matrix")
        a[j], a[pivot] = a[pivot], a[j]
        a[j] = [x/a[j][j] for x in a[j]]
        for i in range(n):
            if i != j:
                a[i] = [x-a[i][j]*y for x, y in zip(a[i], a[j])]
    return tuple(tuple(row[n:]) for row in a)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


@dataclass(frozen=True)
class Polynomial:
    coefficients: tuple  # constant through cubic in the Chebyshev basis
    columns: tuple  # columns of the inverse sample matrix
    radius: Q  # upper bound on 1 + sum |true coefficients|
    entry_error: Q

    def sign(self, ticks):
        """A unanimous sign for every consistent quartic, or zero to abstain."""
        x = -sine(ticks, HOP)
        t = [1, x]
        for _ in range(3):
            t.append(2*x*t[-1]-t[-2])
        nominal = t[4] + dot(t[:4], self.coefficients)
        sensitivity = sum(abs(dot(t[:4], v)) for v in self.columns)
        error = self.radius*(self.entry_error*sensitivity + 16*TOL)
        return 1 if nominal > error else -1 if nominal < -error else 0

    def brackets(self):
        """Find four sign changes, then refine each to 0.0001 Hz grid points."""
        def changes(left, right, step):
            prev = at = None
            for i in range(left, right+1, step):
                sign = self.sign(i)
                if sign:
                    if prev is not None and prev != sign:
                        yield at, i
                    prev, at = sign, i

        coarse = list(changes(-HZ, HZ, 100))
        if len(coarse) != 4:
            raise Unresolved("cannot isolate all four modes")
        return tuple(next(changes(a, b, 1)) for a, b in coarse)


def calibrate(rows, error=EPS):
    """Fit the common annihilating polynomial using four nine-sample rows."""
    if len(rows) != 4 or any(len(row) != 9 for row in rows) or error < 0:
        raise ValueError("supply four sets of nine readings and a nonnegative error")
    z = [[r[4-k]+r[4+k] for k in range(5)] for r in rows]
    inv = inverse([row[:4] for row in z])
    entry = 2*Q(error)
    eta = entry*sum(abs(x) for row in inv for x in row)
    if eta >= 1:
        raise Unresolved("inverse too sensitive to the sample errors")
    c = tuple(-dot(row, [r[4] for r in z]) for row in inv)
    radius = (1+sum(map(abs, c)))/(1-eta)
    return Polynomial(c, tuple(zip(*inv)), radius, entry)


def envelope(s, p, gap):
    """Diagonal difference in counts, monotone in the three arguments."""
    c = 1/(2-4*(s*gap+p*p))
    return 2*(4*M*c*s*p*gap + EPS*(1+2*c))


def pair_interval(inner, outer):
    """Bound the response for two absolute detunings, each in a tick interval.

    Applies also to a pair within the same band. The smaller folded sine
    is p and the larger is s. Enclose s-p separately to avoid cancellation.
    """
    a, b = inner
    c, d = outer
    if not (1000 <= a <= b <= HZ and 1000 <= c <= d <= HZ and a <= d):
        raise ValueError("pair must be ordered, 0.1 to 1 Hz from the centre")
    p0, p1 = sine(a, TARGET_HOP)-TOL, sine(b, TARGET_HOP)+TOL
    s0, s1 = sine(c, TARGET_HOP)-TOL, sine(d, TARGET_HOP)+TOL
    return (envelope(s0, p0, max(0, s0-p1)), envelope(s1, p1, s1-p0))


def drift_bounds(bands, budget, *, independent=False):
    """Upper bounds in counts for two inner, two outer, or one of each.

    Keep a single budget in frequency ticks for all modes, or let each
    mode spend the whole amount. Cover continuous shifts between ticks.
    """
    if budget < 0 or len(bands) != 4:
        raise ValueError("expected four bands and a nonnegative drift budget")
    if any(a > b or a <= 0 <= b for a, b in bands):
        raise Unresolved("need ordered endpoints away from the centre")
    ranges = sorted(tuple(sorted((abs(a), abs(b)))) for a, b in bands)
    i0, i1 = ranges[0][0], max(b for _, b in ranges[:2])
    o0, o1 = ranges[2][0], max(b for _, b in ranges[2:])
    inner = i0-budget, i1+budget
    outer = o0-budget, o1+budget
    if inner[0] < 1000 or outer[1] > HZ or inner[1] >= outer[0]:
        raise Unresolved("bands outside the two separated groups of Study 5a")
    # For a mixed pair, slice the inner interval into closed cells. The
    # left endpoint supplies a lower bound on motion already spent inside.
    def mixed(left):
        spent = 0 if independent else max(0, left-i1)
        return pair_interval((left, left+1), (outer[0], outer[1]-spent))[1]

    cross = (max(map(mixed, range(*inner))) if inner[0] < inner[1]
             else pair_interval(inner, outer)[1])
    return pair_interval(inner, inner)[1], pair_interval(outer, outer)[1], cross


def witness_cost(bands, low, high):
    """Move the two flat modes to 440-low and 440-high. Bound the cost
    uniformly over the calibration intervals. Leave the sharp modes alone.
    """
    if not (0 < low < high and bands[0][1] < bands[1][0] < 0):
        raise ValueError("expected two negative detunings")
    costs = [max(abs(a+t), abs(b+t)) for (a, b), t in zip(bands[:2], (high, low))]
    return sum(costs), max(costs)


# Prescribed competitors, each described by two absolute detunings in ticks.
SEPARATE = (2730, 8870)
SHARED = (2350, 8940)


def target(clip):
    if not 1 <= clip <= 3:
        raise ValueError("choose a target clip from 1 to 3")
    centre = (clip-1)*(2*RATE+RATE//5)+RATE
    return samples("05-transfer.wav", (centre+k*TARGET_HOP for k in (-3, -1, 1, 3)))


def main():
    try:
        calibrate(takes((1, 2, 3, 4))).brackets()
    except Unresolved as exc:
        print("Strikes 1 to 4:", exc)
    rows = takes()
    poly = calibrate(rows)
    print("Strikes 1, 2, 3, 5. Radius factor", float(poly.radius))
    bands = poly.brackets()
    for a, b in bands:
        print(f"  [{440+a/HZ:.4f}, {440+b/HZ:.4f}] Hz")
    clips = [target(i) for i in (1, 2, 3)]
    print("Target clips:", *clips)
    a, b, c, d = clips[0]
    if not a == b == -c == -d or c <= 0:
        raise Unresolved("expected the symmetric target of Study 5a")
    print("Total drift in Hz, old-only upper bounds in counts, lower bound on new tone")
    for motion in (0, 500, 660):
        limits = drift_bounds(bands, motion)
        print(f"{motion/HZ:.3f}", *(f"{float(v):.6f}" for v in limits),
              f"  J >= {float(c-b-max(limits)):.6f}")
    for error in (8, 16):
        wider = calibrate(rows, error).brackets()
        upper = max(drift_bounds(wider, 500))
        print(f"At {error} counts of calibration error and 0.05 Hz of total motion"
              f" the upper bound is {float(upper):.6f} counts")
    for low, high in (SEPARATE, SHARED):
        total, each = witness_cost(bands, low, high)
        level = pair_interval((low, low), (high, high))[0]
        print(f"Old-only pair {low/HZ}, {high/HZ} Hz. Capacity {float(level):.6f}"
              f" counts, fits: {level >= c-b}, total <= {total/HZ}, each <= {each/HZ}")


if __name__ == "__main__":
    main()

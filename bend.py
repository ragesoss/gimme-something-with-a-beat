# SPDX-License-Identifier: GPL-3.0-only
"""How far can the pitch wander? Check the bounds in studies/03p-bend.md.

All sampled rows and lower-bound comparisons use integers. Floating point
suggests multipliers only. Any choices passing the sign and sum checks give
valid inequalities. No numerical optimisation or extra packages are needed.
"""
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate
import json
from math import cos, fsum, isqrt, sin, tau
from pathlib import Path

RATE = 24_000
FRAMES = (*range(720, 2160), *range(3600, 5040))
N = len(FRAMES)
ACTIVE = FRAMES[1:]  # The 180 ms gate is zero at the very first sample.
STEPS = tuple(b-a for a, b in zip(ACTIVE, ACTIVE[1:]))
LOW, HIGH = 4060, 4061  # millihertz
PARTS = 10**7
S = 10**14  # waveform units per peak
D = S*S     # quadratic form units
BUDGET = 11**2 * N * D // 100**2
T = 10**24  # finer arithmetic for the sampled rows
TURN = 6283185307179586476925286
F0 = 1174659071669630241051132055
F1 = 1175337777355020425809789280


def check_constants():
    """Enclose the two frequencies and a full turn to within one unit of T."""
    for j, f in enumerate((F0, F1)):
        target = (440*T)**1200 * 2**(1700+j)
        if not f**1200 < target < (f+1)**1200:
            raise ArithmeticError("frequency out of range")

    def atan_bound(q, n):
        return sum(Fraction((-1)**k, (2*k+1)*q**(2*k+1)) for k in range(n))

    # Machin's identity. Adjacent alternating partial sums bracket arctan(1/q).
    lower = 32*atan_bound(5, 24) - 8*atan_bound(239, 25)
    upper = 32*atan_bound(5, 25) - 8*atan_bound(239, 24)
    if not TURN < T*lower < T*upper < TURN+1:
        raise ArithmeticError("angle constant out of range")


def paths():
    return json.loads(Path(__file__).with_name('bend_paths.json').read_text())


def expand(record):
    """A signed run uses a whole edge allowance. A pair gives length and parts."""
    steps = []
    for item in record['steps']:
        if isinstance(item, int):
            count, fraction = abs(item), PARTS if item > 0 else -PARTS
        else:
            count, fraction = item
        if not (isinstance(count, int) and isinstance(fraction, int)
                and 0 < count <= len(STEPS) and abs(fraction) <= PARTS):
            raise ValueError("invalid pitch increment")
        steps.extend([fraction]*count)
    if len(steps) != len(STEPS):
        raise ValueError("incomplete path")
    return steps


def waves(turns):
    """Cosine and sine in units of T. Reduce to at most half a turn."""
    angle = ((turns+T//2) % T - T//2)*TURN//T
    c, s, term = T, 0, T
    for j in range(1, 37):
        term = term*angle//(j*T)
        signed = -term if j & 2 else term
        if j % 2:
            s += signed
        else:
            c += signed
    return c, s


def decay(i):
    term = total = T
    for j in range(1, 20):
        term = -term*i//(RATE*j)
        total += term
    return total


def nominal(i, f, p):
    x = i-2880
    return (2*RATE*f*x + T*p*x*x)//(2*RATE*RATE)


def gate(i, start, stop):
    return max(0, min(120, i-start, stop-i))


def scaled(v):
    return (v*S + T//2)//T


@lru_cache(None)
def sample(i):
    """Old cosine, old sine and the observation. Each entry within 1/S."""
    a = decay(i)
    x, y = waves(nominal(i, F0, 0))
    h, _ = waves(nominal(i, F1, 0))
    c, s = waves(nominal(i, F1, 170))
    mix = x + h*gate(i, 720, 4320)//240 + (2*c+s)*gate(i, 1440, 5040)//1200
    return tuple(scaled(a*v//T) for v in (x, y, mix))


@lru_cache(None)
def data():
    return tuple(map(sample, FRAMES))


@lru_cache(None)
def upper(path, extra=()):
    angles = extra or (0,)*len(ACTIVE)
    rows = []
    for i, phase in zip(ACTIVE, angles, strict=True):
        a = decay(i)*gate(i, 720, 5040)//120
        c, s = waves(nominal(i, F1, path)+phase)
        rows.append((scaled(a*c//T), scaled(a*s//T)))
    return rows


def error(rows, high, old_coeff, high_coeff):
    """Upper bound on the sum of squared errors, in units of D squared."""
    coeff = [round(z*S) for z in (*old_coeff, -1., *high_coeff)]
    pad = sum(map(abs, coeff))
    total = 0
    for low, u in zip(rows, high, strict=True):
        value = sum(a*b for a, b in zip((*low, *u), coeff, strict=True))
        total += (abs(value)+pad)**2
    return total


def witness(record, extra=()):
    ticks = accumulate((dn*part for dn, part in zip(STEPS, expand(record))), initial=0)
    phases = tuple(n*HIGH*T//(PARTS*1000*RATE) for n in ticks)
    high = [(0, 0), *upper(0, phases), *([(0, 0)]*len(extra))]
    return error(data()+outside(extra), high, record['old'], record['upper'])


def outside(extra):
    """Samples on which every possible upper note is silent."""
    if any(not (0 <= i < 720 or 5040 <= i < 5760) for i in extra):
        raise ValueError("expected a frame outside the note")
    return tuple(map(sample, extra))


def held():
    """One 150 ms fit that works on the entire 240 ms passage."""
    high = []
    for i in range(5760):
        a = decay(i)*gate(i, 720, 4320)//120
        high.append(tuple(scaled(a*v//T) for v in waves(nominal(i, F1, 0))))
    return error(map(sample, range(5760)), high, (.95767, -.03631), (.69473, .01620))


def smooth_phase(i):
    """Integral in turns of a smooth 4.25 Hz example, in units of T."""
    # Quarter Hz at the boundaries, joined with 3u^2 - 2u^3.
    values = (-15, 2, -17, -1, 17, 17, 17)
    width = 720
    if not 720 <= i <= 5040:
        raise ValueError("expected a sample on the long note")
    k = min((i-720)//width, len(values)-2)
    n = i-720-k*width
    total = sum((values[j]+values[j+1])*width for j in range(k))
    left, right = values[k:k+2]
    area = (total + 2*left*n)*width**3 + (right-left)*n**3*(2*width-n)
    return area*T//(8*RATE*width**3)


def smooth():
    high = [(0, 0), *upper(0, tuple(map(smooth_phase, ACTIVE)))]
    return error(data(), high, (1.11592, .38270), (.23569, -.55617))


def edge_cos(step, limit):
    """Lower bound on cos(maximum phase change relative to the nominal path)."""
    den = RATE*1000
    if not 0 <= 2*limit*step < den:
        raise ValueError("phase increment must be less than half a turn")
    return scaled(waves(limit*step*T//den)[0])-1


def multipliers(path, record):
    """Suggest diagonal and edge weights from a trial fit. See the study."""
    if record is None:
        return [0]*len(ACTIVE), [500*S if k == 1 else 0 for k in STEPS]
    b0, b1 = record['old']
    u, v = record['upper']
    factor = record['scale']/(u*u+v*v)
    steps = expand(record)
    delta = tau*LOW/(1000*RATE)
    turns = accumulate((k*n for k, n in zip(STEPS, steps)), initial=0)
    diag, derivative = [], []
    for tick, (a, b, y), (p, q) in zip(turns, data()[1:], upper(path)):
        angle = tick*delta/PARTS
        c, s = cos(angle), sin(angle)
        x, z = (p*c-q*s)/S, (p*s+q*c)/S
        high = u*x+v*z
        r = factor*(high+(b0*a+b1*b-y)/S)
        diag.append(-r*high)
        derivative.append(r*(v*x-u*z))
    mean = fsum(diag)/len(diag)
    weights = [round(S*(a-mean)) for a in diag]
    weights[-1] -= sum(weights)
    edges = []
    tail = 0.
    for j in reversed(range(len(steps))):
        tail += derivative[j+1]
        k = STEPS[j]
        m = 0.
        if abs(steps[j]) == PARTS:
            m = max(0., (-tail if steps[j] > 0 else tail)/sin(k*delta))
        if k == 1:
            m += record['extra']
        edges.append(round(m*S))
    return weights, edges[::-1]


def lower_form(rows):
    """Lower bound on the Gram of [old cosine, old sine, observation].

    Each raw outer product of at most five rounded entries can exceed the
    exact one by at most 25*S times identity in units of D.
    """
    M = [[sum(row[j]*row[k] for row in rows) for k in range(3)] for j in range(3)]
    for j in range(3):
        M[j][j] -= len(rows)*25*S
    return M


def eliminate(path, record, limit):
    """Eliminate a chain of two-vectors. Return a 3 by 3 integer lower bound."""
    diag, edges = multipliers(path, record)
    if sum(diag) or min(edges) < 0:
        raise ArithmeticError("invalid multipliers")
    correction = [a*S-25*S for a in diag]
    cosines = {k: edge_cos(k, limit) for k in set(STEPS)}
    for i, (k, m) in enumerate(zip(STEPS, edges)):
        correction[i] += m*cosines[k]
        correction[i+1] += m*cosines[k]
    # Local pivot and two rows coupling it to the three global variables.
    a = b = d = 0
    x, z = [0]*3, [0]*3
    M = lower_form(data())
    M[2][2] -= BUDGET
    for i, ((p, q), h, weight) in enumerate(zip(upper(path), correction, [*edges, 0])):
        a += p*p+h
        b += p*q
        d += q*q+h
        det = a*d-b*b
        if a <= 0 or det <= 0:
            raise ArithmeticError(f"nonpositive pivot at frame {ACTIVE[i]}")
        row = data()[i+1]
        for j in range(3):
            x[j] += p*row[j]
            z[j] += q*row[j]
        u = [d*xj-b*zj for xj, zj in zip(x, z)]
        v = [a*zj-b*xj for xj, zj in zip(x, z)]
        # Subtract C' pivot^{-1} C. Each rounded entry errs by less
        # than one unit. Pay five units on each remaining diagonal.
        for j in range(3):
            M[j][j] -= 5
            for k in range(j+1):
                M[j][k] -= (u[j]*x[k]+v[j]*z[k])//det
                M[k][j] = M[j][k]
        m = weight*S
        x, z = [m*r//det for r in u], [m*r//det for r in v]
        a, b, d = -m*m*d//det-5, m*m*b//det, -m*m*a//det-5
    return M


def positive(M):
    a, b, c = M[0]
    _, d, e = M[1]
    f = M[2][2]
    return min(a, a*d-b*b, a*(d*f-e*e)-b*(b*f-c*e)+c*(b*e-c*d)) > 0


def cover(matrices, max_depth=22):
    """Cover all nonzero real triples up to scaling by three square faces."""
    count = depth = 0
    for k in range(3):
        i, j = (k+1)%3, (k+2)%3
        stack = [(0, 0, 0)]
        while stack:
            x, y, n = stack.pop()
            depth = max(n, depth)
            z = 1 << n
            for M in matrices:
                a, b, c = M[i][i], M[i][j], M[i][k]
                d, e, f = M[j][j], M[j][k], M[k][k]
                u, v = a*x+b*y+c*z, b*x+d*y+e*z
                centre = x*u+y*v+z*(c*x+e*y+f*z)
                if centre > 2*(abs(u)+abs(v))+abs(a)+2*abs(b)+abs(d):
                    count += 1
                    break
            else:
                if n >= max_depth:
                    raise ArithmeticError(f"uncovered square on face {k} at {(x,y,z)}")
                stack.extend((2*x+s, 2*y+t, n+1) for s in (-1, 1) for t in (-1, 1))
    return count, depth


def reject_short():
    silent = [sample(i) for i in FRAMES if i <= 1440 or i >= 4320]
    M = lower_form(silent)
    M[2][2] -= BUDGET
    if not positive(M):
        raise ArithmeticError("the short note needs a different check")


def long_forms(records, limit):
    for path, name in [(-170, 'down'), (170, 'up')]:
        if not positive(eliminate(path, records[name], limit)):
            raise ArithmeticError(f"unresolved {name}")
    return [eliminate(0, trial, limit) for trial in [None, *records['hold']]]


def add_sample(forms, i):
    more = lower_form(outside((i,)))
    return [[[v+w for v, w in zip(x, z)] for x, z in zip(M, more)] for M in forms]


def show(label, total):
    if total >= BUDGET*D:
        raise ArithmeticError(f"outside budget: {label}")
    # Round upwards, always relative to the same 2880 samples.
    scale = 10**12
    bound = isqrt(total*scale**2//(N*D*D))+1
    print(label, f"< {bound/scale:.12f}")


if __name__ == '__main__':
    check_constants()
    checks = paths()
    show("150 ms, all frames", held())
    show("180 ms, smooth 4.25 Hz", smooth())
    show("180 ms, 4.061 Hz", witness(checks['witness']))
    reject_short()
    print("4.060 Hz, covering squares and depth", cover(long_forms(checks, LOW)))
    forms = long_forms(checks, HIGH)
    for i in (29, 5096):
        show(f"4.061 Hz plus frame {i}", witness(checks['witness'], (i,)))
        print(f"4.061 Hz plus frame {i+1}, squares and depth", cover(add_sample(forms, i+1)))

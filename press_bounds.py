# SPDX-License-Identifier: GPL-3.0-only
"""Study 3k. Integer bounds on concrete performances, before rounding.

Every prediction is in units of 1/COUNT_SCALE of a count and is within
ERROR of its exact value in those units. See studies/03k-minimum.md
for the error budget. No fitted models or timing grids enter this check.
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import repeat
from math import ceil, factorial, floor

from contact import MODES, NOMINAL, STRIDE, readings
from damped import PI
from joint_press import LENGTH, MAX_MS, MIN_MS, OLD, PER_MS

SCALE = 10**21
COEFF = 10**7
COUNT_SCALE = SCALE*COEFF
ERROR = COUNT_SCALE//10**9
LOG = 2*sum(Q(1, k*5**k) for k in range(1, 40, 2))  # log(3/2)


@lru_cache(maxsize=None)
def root(ratio):
    """Floor of SCALE times the one-frame multiplier, by integer powers."""
    lo, hi = 0, SCALE
    target = ratio.numerator*SCALE**STRIDE
    while hi-lo > 1:
        mid = (lo+hi)//2
        if mid**STRIDE*ratio.denominator <= target:
            lo = mid
        else:
            hi = mid
    return lo


def rotations():
    """All carrier phases, from a single step through pi/300 radians."""
    theta = PI/300

    def series(start):
        return floor(SCALE*sum((-1)**(k//2)*theta**k/factorial(k)
                               for k in range(start, 13, 2)))

    c, s = series(0), series(1)
    x, y = SCALE, 0
    for _ in range(600):
        yield x, y
        x, y = (x*c-y*s)//SCALE, (x*s+y*c)//SCALE


def decay(value, factor, n):
    for _ in range(n):
        yield value
        value = value*factor//SCALE


def mode(order, ratio, phases):
    for i, level in enumerate(decay(SCALE, root(ratio), LENGTH)):
        x, y = phases[11*order*i % 600]
        yield level*x//SCALE, level*y//SCALE


@lru_cache(maxsize=1)
def basis():
    phases = tuple(rotations())
    columns = [mode(h, r, phases) for h, _, r in MODES]
    return tuple((*a, *b, *c, *d) for a, b, c, d in zip(*columns))


def initial_gain(loss):
    """Exp(-x) during the rise or at the first subsequent frame."""
    x = floor(SCALE*LOG*loss*PER_MS/STRIDE)
    if not 0 <= 3*x <= SCALE:
        raise ValueError("outside the small-exponent bound")
    value = SCALE
    for k in range(20, 0, -1):
        value = SCALE-(value*x)//(k*SCALE)
    return value


def gains(t, w):
    """Unit gain, quadratic accumulated loss, then geometric decay."""
    first = ceil(PER_MS*(t-w/2))
    after = ceil(PER_MS*(t+w/2))
    yield from repeat(SCALE, first)
    for i in range(first, after):
        u = Q(i, PER_MS)-t
        yield initial_gain((u+w/2)**2/(2*w))
    level = initial_gain(Q(after, PER_MS)-t)
    yield from decay(level, root(NOMINAL), LENGTH-after)


def waveform(model):
    """Scale the eight decimal coefficients exactly, then mix the strings."""
    t, w, values = model
    t, w = Q(t), Q(w)
    if not MIN_MS <= t <= MAX_MS or w not in (0, Q(16001, 1000)):
        raise ValueError("expected a step or a 16.001 ms rise in the timing window")
    if len(values) != 8 or sum(map(abs, values)) > 50000:
        raise ValueError("outside the coefficient bound")
    scaled = [Q(x)*COEFF for x in values]
    if any(x.denominator != 1 for x in scaled):
        raise ValueError("coefficients need more than seven decimal places")
    a, b, c, d, e, f, g, h = map(int, scaled)
    for (x, y, z, r, u, v, p, q), level in zip(basis(), gains(t, w), strict=True):
        yield (a*x+b*y+e*u+f*v)*level//SCALE + c*z+d*r+g*p+h*q


def check(model, old):
    samples = tuple(waveform(model))
    err = sum((abs(samples[i]-COUNT_SCALE*y)+ERROR)**2
              for i, y in zip(OLD, old, strict=True))
    if err > (175*COUNT_SCALE)**2:
        raise ValueError("original error allowance exceeded")
    return samples


def marked(pair, old, *, shared=()):
    """All frames where these two performances cannot share a reply."""
    if pair[0][1] != 0 or pair[1][1] <= 16:
        raise ValueError("expected durations more than sixteen ms apart")
    a, b = (check(model, old) for model in pair)
    for i, value in shared:
        if max(abs(s[i]-value*COUNT_SCALE) for s in (a, b))+ERROR > 7*COUNT_SCALE:
            raise ValueError("reply outside the shared allowance")
    frames = set()
    for i, (x, y) in enumerate(zip(a, b, strict=True)):
        margin = abs(x-y)-14*COUNT_SCALE
        if abs(margin) <= 2*ERROR:
            raise ValueError("unresolved comparison with fourteen counts")
        if margin > 0:
            frames.add(i)
    return frozenset(frames)


def supports(pairs):
    old = readings(2)
    return tuple(marked(pair, old) for pair in pairs)

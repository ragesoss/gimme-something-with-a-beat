# SPDX-License-Identifier: GPL-3.0-only
"""Choose two frames before a hammer strike is known. See studies/02f-before.md.

The reader is estimate(). The rest checks its worst error and three
limitations on ANY choice of early frames. Only synthetic motion is used.
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt

from damped import FIXED, HOP, IDENTITY, RATE, RMS, exponential, multiply
from fading import COMMON, UNEQUAL, LATE, dynamics
from paired import RISE, ramp
from transfer import dot

PAIR = (10432, 21313)
FRAMES = tuple(RATE+k for k in LATE)+PAIR  # tail first in every score
MODES = tuple(product(("A middle", "B middle"), (COMMON, UNEQUAL)))
MIN_HIT, MAX_HIT = 10000, 18000
CENTER = (MAX_HIT+MIN_HIT)//2
RADIUS = (MAX_HIT-MIN_HIT)//2
WIDTH = Q(1, 250)
HALF = RISE//2

# The first two decisions use only the tail. Weight denominators are 10^4.
PIANO = (8536, -411, 1337, 63, -2666, 340, 338, -230, 1993, -237, -3689, 397)
LOSSES = ((133, -5501, -955, 1180, -513, -31, 723, 766, 253, 3882, 958, -7070),
          (-1378, 303, -415, -2440, 40, -2362, 31, 7690, 916, -4592, -648, -2195))
PIANO_CUT = -4600
LOSS_CUT = (-110, -220)
# One timing score for each (piano, loss profile), in MODES order.
UNIT = 10**7
TIME = (
    (432175, 40802, 3236873, 9440, -3311818, -54289, 3523851, 43021,
     -3596355, 1161, 2669429, -22008, 5166425, -4380822),
    (528906, -105393, 3238306, -247369, -3257281, 430544, 3359246, -202057,
     -3454005, -189745, 2622700, 261479, 5106658, -4695710),
    (-4078505, -59055, 4897041, 17998, 2254689, 28730, -3293279, -8837,
     -1518637, -41313, 4719042, 50403, 1988297, -3862328),
    (-3857458, 77597, 4810162, 646154, 2265743, -117736, -3312690, -1028874,
     -1549343, 1239805, 4821852, -371779, 1711769, -3758014),
)
# Threshold in counts at 900 ms and fall in counts per ms, both times 100.
LINES = ((-5750, 128), (-5086, 113), (-9350, 270), (-7800, 270))


def estimate(counts):
    """Estimate midpoint in milliseconds. Requires the experiment's stated priors.

    The first decisions need only be correct near the ends of the window.
    They are not an instrument identification test for arbitrary inputs.
    """
    if len(counts) != len(FRAMES):
        raise ValueError("supply twelve tail counts then two early counts")
    piano = int(dot(PIANO, counts[:12]) < 10000*PIANO_CUT)
    loss = int(dot(LOSSES[piano], counts[:12]) < 10000*LOSS_CUT[piano])
    index = 2*piano+loss
    c, slope = LINES[index]
    delay = Q(c*UNIT-100*dot(TIME[index], counts), slope*UNIT)
    return 982+min(36, max(0, delay))


# Uniform certificate. On [900,936] and [1064,1100] cover time by 1/4 ms
# pieces. The spread and final strength vary across their whole intervals.
OFFSETS = tuple(WIDTH*i/3 for i in (-3, -1, 1, 3))
STRENGTHS = (Q(79, 10), Q(8), Q(81, 10))
BLOCK = 36*24
STEP = 2  # frames per interpolation node
ORIGINS = (900*24, 1064*24)


@lru_cache(maxsize=512)
def flow(index, spread, gamma, frames):
    """Constant motion over at most 1.1 s, using extra scaling for long steps."""
    if not 0 <= frames <= 26400:
        raise ValueError("check time span")
    label, loss = MODES[index]
    return exponential(dynamics(loss, label, gamma, spread), frames, 15)


def successive(state, matrix, steps):
    for _ in range(steps):
        yield state
        state = multiply(state, matrix)


@lru_cache(maxsize=32)
def before(index, spread, origin, block=BLOCK, step=STEP):
    """Transposed response to the three kicks at successive possible rise starts."""
    motion = flow(index, spread, 0, origin-HALF)
    first = tuple(zip(*motion))[4:7]
    stride = tuple(zip(*flow(index, spread, 0, step)))
    return tuple(successive(first, stride, block//step+1))


def scores(index):
    coarse = (PIANO, LOSSES[index//2])
    return tuple(tuple(1000*x for x in row)+(0, 0) for row in coarse)+(TIME[index],)


@lru_cache(maxsize=64)
def response(index, spread, gamma, weights, extra=()):
    """Linear readouts of the final motion, two possible presses and early terms."""
    hop = flow(index, spread, gamma, HOP)
    tail = [IDENTITY[-1]]
    for _ in LATE[1:]:
        tail.append(multiply((tail[-1],), hop)[0])
    # Extra probes follow all fourteen original score positions. Measure
    # their delays from the first tail frame, splitting long transitions.
    for frame in extra:
        if not FRAMES[0] <= frame < 60000:
            raise ValueError("extra frames must lie in the tail of the note")
        delay = frame-FRAMES[0]
        row = IDENTITY[-1]
        while delay:
            step = min(26400, delay)
            row = multiply((row,), flow(index, spread, gamma, step))[0]
            delay -= step
        tail.append(row)
    # Keep each row's integer weight factor throughout the check.
    weighted = tuple(tuple(dot(w[:12]+w[14:], col) for col in zip(*tail)) for w in weights)
    early = [flow(index, spread, 0, f)[-1][4:7] for f in PAIR]
    constants = tuple(tuple(dot(w[12:14], col) for col in zip(*early)) for w in weights)
    label, loss = MODES[index]
    sudden = multiply(flow(index, spread, gamma, HALF), flow(index, spread, 0, HALF))
    gradual = ramp(loss, label, gamma, forward=True, spread=spread)
    return weighted, constants, (sudden, gradual)


def series(index, spread, gamma, origin):
    """Eighteen coefficients at each time. Two laws, three scores, three kicks."""
    return weighted_series(index, spread, gamma, origin, BLOCK, STEP, scores(index))


def weighted_series(index, spread, gamma, origin, block, step, weights, *, extra=()):
    """Coefficients in law, score, kick order at each midpoint in a frame grid."""
    if step <= 0 or block % step or not 900*24 <= origin <= origin+block <= 1100*24:
        raise ValueError("check midpoint grid")
    if any(len(w) != len(FRAMES)+len(extra) for w in weights):
        raise ValueError("give one weight per observation")
    weighted, constants, changes = response(index, spread, gamma, weights, extra)
    # Work from the latest midpoint back, so every propagation is forward.
    delay = FRAMES[0]-origin-block-HALF
    end = multiply(weighted, flow(index, spread, gamma, delay))
    inc = flow(index, spread, gamma, step)
    starts = before(index, spread, origin, block, step)
    result = []
    for left, right in zip(successive(end, inc, len(starts)), reversed(starts)):
        coeff = []
        for change in changes:
            rows = multiply(left, change)
            for row, early in zip(rows, constants):
                coeff.extend(dot(row, col)//FIXED+c for col, c in zip(right, early))
        result.append(tuple(coeff))
    return result[::-1]


def quadratic(a, b, c):
    """Bernstein coefficients from equispaced samples, with a factor of two."""
    return (tuple(2*x for x in a), tuple(4*y-x-z for x, y, z in zip(a, b, c)),
            tuple(2*z for z in c))


def cubic(a, b, c, d):
    """Bernstein coefficients from equispaced samples, with a factor of six."""
    return (tuple(6*x for x in a),
            tuple(-5*w+18*x-9*y+2*z for w, x, y, z in zip(a, b, c, d)),
            tuple(2*w-9*x+18*y-5*z for w, x, y, z in zip(a, b, c, d)),
            tuple(6*z for z in d))


def controls(index, origin):
    """Tensor product controls over spread, strength and each midpoint cell."""
    offsets = []
    for spread in OFFSETS:
        lines = [series(index, spread, gamma, origin) for gamma in STRENGTHS]
        offsets.append(list(zip(*(quadratic(*v) for v in zip(*lines)))))
    for gammas in zip(*offsets):
        for values in zip(*(cubic(*v) for v in zip(*gammas))):
            for i in range(0, len(values)-1, 3):
                for j, row in enumerate(cubic(*values[i:i+4])):
                    yield i+j, row


DEN = 6*2*6*FIXED*UNIT


def margins(index, origin):
    """Least signed control in each decision, in counts before error allowances."""
    if origin not in ORIGINS:
        raise ValueError("check midpoint block")
    cuts = (PIANO_CUT*DEN, LOSS_CUT[index//2]*DEN)
    signs = (1 if index < 2 else -1, 1 if index%2 == 0 else -1,
             1 if origin == ORIGINS[0] else -1)
    c, slope = LINES[index]
    lowest = [10**6*DEN]*3
    for node, row in controls(index, origin):
        thresholds = (*cuts, (12*c-node*slope)*(DEN//1200))
        for i, (sign, threshold) in enumerate(zip(signs, thresholds)):
            for first in (3*i, 9+3*i):
                x, y, z = row[first:first+3]
                # Minimise a linear function over [10000,18000]^3.
                support = sign*(CENTER*(x+y+z)-threshold)-RADIUS*(abs(x)+abs(y)+abs(z))
                lowest[i] = min(lowest[i], support)
    return tuple(Q(v, DEN) for v in lowest)


def certify():
    """Check all three comparisons for every possible performance, or fail."""
    results = {}
    for i in range(len(MODES)):
        for row in scores(i):
            if dot(row, row)*10000**2 > (10001*UNIT)**2:
                raise ValueError("update the noise allowance")
        for origin in ORIGINS:
            least = margins(i, origin)
            # 0.7 count for interpolation and arithmetic, then measurement error.
            if min(least) <= Q(943, 10):
                raise ValueError(f"insufficient margin at {MODES[i]}, block {origin}")
            results[i, origin] = least
    return results


# Lower bounds. All histories use A with unequal losses and a press
# on the middle string. The kicks below are in hundredths of a
# count. Each pair is fixed BEFORE any early frames are selected.
def history(ms, tenths, offset, *hundredths, rise=False):
    return ms, Q(tenths, 10), Q(offset, 100000), tuple(Q(h, 100) for h in hundredths), rise


UNCALIBRATED = (history(900, 48, 0, 1002900, 1015200, 1021800),
                history(1100, 40, 0, 1000000, 1000000, 1020700))
SINGLE = (history(920, 81, 400, 1002498, 1027259, 1042960),
          history(1100, 79, 200, 1000000, 1000000, 1039118))
DOUBLE = (history(940, 81, 400, 1002828, 1019218, 1030397, rise=True),
          history(1100, 79, 200, 1000000, 1000000, 1028056))
REPLY = (2561, -1096, -6325, 37, 5732, 982, -1671, -560, -843, -746, -453, 1137)
PREVIOUS = (history(933, 81, -78, 1004690, 1022385, 1060543),
            history(1100, 79, -400, 1000000, 1000000, 1039923))
OLD_COUNTS = (2498, -1082, -6314, 44, 5767, 969, -1697, -569, -869, -725, -400, 1136,
              -5712, 233)


def trajectory(case, frames):
    """Fixed-point velocities in increasing frame order, outside the press."""
    ms, gamma, spread, hit, rise = case
    if not (900 <= ms <= 1100 and 4 <= gamma <= 12 and abs(spread) <= WIDTH
            and len(hit) == 3 and all(MIN_HIT <= h <= MAX_HIT for h in hit)):
        raise ValueError("outside the hammer family")
    state = tuple((int(x*FIXED),) for x in (0, 0, 0, 0, *hit, 0))
    left, right = 24*ms-HALF*rise, 24*ms+HALF*rise
    previous = 0
    for frame in frames:
        if not previous < frame < 60000:
            raise ValueError("request increasing frames in the note")
        if left < frame < right:
            raise ValueError("reading inside a ramp")
        if previous < right <= frame:
            state = multiply(flow(1, spread, 0, left-previous), state)
            if rise:
                change = ramp(UNEQUAL, "A middle", gamma, forward=True, spread=spread)
                state = multiply(change, state)
            previous = right
        strength = gamma if previous >= right else 0
        state = multiply(flow(1, spread, strength, frame-previous), state)
        yield state[-1][0]
        previous = frame


def predictions(case, early=()):
    """Unrounded predictions in score order."""
    data = tuple(trajectory(case, (*early, *FRAMES[:12])))
    return data[len(early):]+data[:len(early)]


def common(a, b):
    return (a+b+FIXED)//(2*FIXED)


def shared_counts():
    return REPLY+tuple(map(common, *(trajectory(case, PAIR) for case in DOUBLE)))


def rms_bound(squared, n):
    """Upper bound in counts, allowing 0.001 additional error per prediction."""
    return Q(isqrt(10**12*squared//(FIXED**2*n))+1, 10**6)+Q(1, 1000)


def collision(cases, n):
    """One common answer per frame. Bound both errors for any n early choices."""
    if n not in (1, 2):
        raise ValueError("choose one or two early samples")
    frames = range(192, 21361)
    result = []
    early = tuple(tuple(trajectory(case, frames)) for case in cases)
    tail = tuple(predictions(case) for case in cases)
    replies = REPLY if cases == DOUBLE else tuple(map(common, *tail))
    uniform = tuple(map(common, *early))
    for a, b in zip(early, tail):
        worst = max(abs(x-y*FIXED) for x, y in zip(a, uniform))
        cost = sum((x-y*FIXED)**2 for x, y in zip(b, replies))
        result.append(rms_bound(cost+n*worst**2, 12+n))
    return tuple(result)


def old_pair():
    for case in PREVIOUS:
        values = predictions(case, (12914, 21314))
        yield rms_bound(sum((v-y*FIXED)**2 for v, y in zip(values, OLD_COUNTS)), 14)


if __name__ == "__main__":
    for (i, start), margin in certify().items():
        print(MODES[i], start//24, "ms block", tuple(round(float(x), 3) for x in margin))
    for cases, n in ((UNCALIBRATED, 2), (SINGLE, 1), (DOUBLE, 2)):
        print("Any", n, "early", [case[0] for case in cases], "ms",
              "RMS bounds", tuple(map(float, collision(cases, n))))
    print("Previous pair, RMS bounds", tuple(map(float, old_pair())))
    print("Shared counts", shared_counts(), "estimate", float(estimate(shared_counts())))

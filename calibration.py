# SPDX-License-Identifier: GPL-3.0-only
"""Can one press date another? See studies/02g-calibration.md.

learn() reads only the reference. locate() takes its result and the target.
certify() verifies the thresholds for the continuous family of performances.
"""

from fractions import Fraction as Q

from before import (CENTER, FIXED, FRAMES, OFFSETS, PAIR, RADIUS, common, cubic,
                    predictions, rms_bound, weighted_series)
from transfer import dot

# Each line uses the same twelve tail and two early frames as Study 2f.
WEAK = (4493, -2012, -11188, 26, 9974, 1894, -2357, -1124, -2472, -1303, 262, 2036,
        14043, 211)
STRONG = (4628, -2035, -11430, 68, 10265, 1833, -2760, -1063, -1949, -1343, -293, 2062,
          14043, 211)
TARGET = (2541, -1127, -6320, 24, 5659, 1043, -1426, -613, -1246, -738, -2, 1144, 7867, 123)
PATTERN = (16, 0, -16, 0, 0, 0, 32, 0, -48, 0, 64, 0, 0, 0)
PLUS = tuple(x+e for x, e in zip(WEAK, PATTERN))
MINUS = tuple(x-e for x, e in zip(STRONG, PATTERN))


def press(ms, strength, hits=(18000,)*3):
    """Sudden press on A with unequal losses and zero spread offset."""
    return ms, Q(strength, 100), 0, hits, False


# Each pair in the WAV plays a reference, then one explanation of the target.
SOFT = (press(900, 400), press(1100, 400, (10000, 10000, 10065)))
FIRM = (press(1100, 518), press(900, 518, (10149, 10157, 10152)))
BEAT = (press(1000, 415, (10024, 10074, 10084)), press(1000, 496, (10108, 10046, 10169)))
OTHER = (press(1100, 400, (16480, 10000, 16280)), press(980, 518, (16645, 10123, 16364)))
# Two possible albums with the disputed press on the beat.
DRIFT = (
    ((900, Q("4.041"), Q("-.0001"), (18000, 17998, 18000), False),
     (1000, Q("4.141"), Q("-.0006"), (10019, 10076, 10078), False)),
    ((1100, Q("5.13"), 0, (17992, 18000, 17991), False),
     (1000, Q("4.97"), 0, (10109, 10046, 10170), False)))


def midpoint_counts(a, b):
    return tuple(map(common, predictions(a, PAIR), predictions(b, PAIR)))


def error(case, counts):
    if len(counts) != len(FRAMES):
        raise ValueError("supply fourteen counts")
    sq = sum((x-y*FIXED)**2 for x, y in zip(predictions(case, PAIR), counts))
    return rms_bound(sq, len(FRAMES))


# Each row is a linear contrast on fourteen counts, divided by UNIT.
# Only the verified inequalities matter, not how the weights were found.
UNIT = 10**6
PROFILE = (5958, 187089, -2885, 132606, -104984, -521650, 71718, 389595, 66547,
           261535, -18062, -536073, 319770, 210995)
LOW = (-218660, 30958, 207484, 38001, -11677, -47285, -372087, 37310, 579575,
       3864, -650330, 8615, -38386, 64223)
HIGH = (152926, 17391, 35801, -18907, -190877, 38376, 339123, -32931, -543256,
        33418, 642438, -101811, -171396, -268260)
AFTER = (319552, 27410, -142468, 22513, -41663, -48818, 223108, 5919, -462351,
         66003, 720070, -85393, -199239, -196943)
BEFORE = (-155269, -69457, 94822, 83123, 66404, -83448, -303318, 66888, 509032,
          -57628, -646007, 86360, 73046, 393400)
LATER = (316924, 23855, -108545, 21305, -71629, -43741, 241891, 1492, -472618,
         65444, 717881, -79603, -149565, -222456)
EARLIER = (-134179, -65236, 54758, 92929, 96574, -101595, -321810, 77060, 510951,
           -52994, -622505, 77461, 15659, 423464)
CUT = {PROFILE: 1000, LOW: -4833, HIGH: -4357, AFTER: 7, LATER: 6, BEFORE: 1, EARLIER: 3}


def excludes(row, counts, rms, *, cut=None):
    """Even the largest allowed increase in this score falls short of its cut."""
    if len(counts) != len(FRAMES) or rms < 0:
        raise ValueError("supply fourteen counts and a nonnegative error budget")
    gap = (CUT[row] if cut is None else cut)*UNIT-dot(row, counts)
    return gap > 0 and gap**2 > len(counts)*Q(rms)**2*dot(row, row)


def learn(counts, rms):
    """Enclose the extra loss per second using one independent note."""
    if not excludes(PROFILE, counts, rms):
        return 4, 12
    low = Q("5.125") if excludes(HIGH, counts, rms) else 4
    high = Q("4.045") if excludes(LOW, counts, rms) else 12
    if low > high:
        raise ValueError("no compatible reference")
    return low, high


def locate(counts, prior=(4, 12), drift=0, rms=25):
    """Enclose every compatible midpoint, in ms. Any tightened end is strict.

    Use exact fractions or decimal strings for the strength drift. These
    necessary tests do not certify existence for arbitrary counts.
    """
    lo, hi = prior
    drift = Q(drift)
    if drift < 0 or not 4 <= lo <= hi <= 12:
        raise ValueError("check strength interval and drift")
    if excludes(PROFILE, counts, rms):
        if hi+drift <= Q("4.095") and excludes(AFTER, counts, rms):
            return 1010, 1100
        if hi+drift <= Q("4.135") and excludes(LATER, counts, rms):
            return 1000, 1100
        if lo-drift >= Q("5.075") and excludes(BEFORE, counts, rms):
            return 900, 990
        if lo-drift >= Q("4.985") and excludes(EARLIER, counts, rms):
            return 900, 1000
    return 900, 1100


def controls(index, weights, start, stop, a, b, step, offsets=OFFSETS, *, extra=()):
    """Bernstein controls for the two laws, each a row of three kick coefficients."""
    # a, b measure strength in thousandths. Each time cell spans three steps.
    if 24*(stop-start) % (3*step):
        raise ValueError("incomplete time cell")
    grid = []
    for d in offsets:
        samples = [weighted_series(index, d, Q(3*a+j*(b-a), 3000),
                                   24*start, 24*(stop-start), step, (weights,), extra=extra)
                   for j in range(4)]
        grid.append(list(zip(*(cubic(*row) for row in zip(*samples)))))
    for by_spread in zip(*grid):
        for values in zip(*(cubic(*row) for row in zip(*by_spread))):
            for j in range(0, len(values)-1, 3):
                for row in cubic(*values[j:j+4]):
                    yield row[:3]
                    yield row[3:]


def allowance(a, b, step):
    """Joint interpolation and fixed point allowance for a unit length score."""
    # Three cubics in strength, time, spread order.
    strength = Q(118000, 162)*Q(b-a, a)**4
    time = Q(118000*b*5600**3, 1000*24*81)*Q(3*step, 24000)**4
    spread = Q(1, 1000)
    return strength+2*time+4*spread+Q(1, 100)


def lower(index, weights, start, stop, a, b, step, *, offsets=OFFSETS, extra=()):
    """Lower bound on a noiseless score for every hammer and both press laws."""
    if len(weights) != len(FRAMES)+len(extra) or dot(weights, weights)*10000**2 > (10001*UNIT)**2:
        raise ValueError("check weight length")
    # Keep the original energy allowance with more than fourteen readings.
    if extra and sum(map(abs, weights)) > 3740000:
        raise ValueError("check absolute weight sum")
    if not OFFSETS[0] <= offsets[0] < offsets[-1] <= OFFSETS[-1] or tuple(offsets) != tuple(
            offsets[0]+i*(offsets[-1]-offsets[0])/3 for i in range(4)):
        raise ValueError("use four equally spaced spreads within the model")
    least = min(CENTER*(x+y+z)-RADIUS*(abs(x)+abs(y)+abs(z))
                for x, y, z in controls(index, weights, start, stop, a, b, step, offsets,
                                        extra=extra))
    return Q(least, 6**3*FIXED*UNIT)-allowance(a, b, step)


def checks():
    """Excluded boxes. Each step size is in frames. Strengths are in thousandths."""
    for i in (0, 2, 3):
        yield i, PROFILE, 900, 1100, ((4000, 8), (6000, 8), (9000, 8), (12000, 0))
    yield 1, LOW, 900, 1100, (
        (4045, 2), (4500, 4), (5800, 5), (8000, 8), (12000, 0))
    yield 1, HIGH, 900, 1100, ((4000, 4), (4600, 2), (5125, 0))
    yield 1, AFTER, 900, 1010, ((4000, 2), (4095, 0))
    yield 1, LATER, 900, 1000, ((4000, 2), (4135, 0))
    for row, start, minimum in ((BEFORE, 990, 5075), (EARLIER, 1000, 4985)):
        yield 1, row, start, 1100, (
            (minimum, 2), (5500, 4), (7000, 5), (9500, 5), (12000, 0))


def verify(boxes, cuts):
    """Check the noiseless lower bound for each region against its score cut."""
    results = {}
    for index, weights, start, stop, grid in boxes:
        least = min(lower(index, weights, start, stop, a, b, step)
                    for (a, step), (b, _) in zip(grid, grid[1:]))
        if least <= cuts[weights]:
            raise ValueError(f"insufficient margin for {index}, {start}, {stop}, {grid}")
        results[index, weights] = least
    return results


def certify():
    """Verify each cut independently of the particular counts in the study."""
    return verify(checks(), CUT)


if __name__ == "__main__":
    for y, budget in ((WEAK, 5), (STRONG, 5), (WEAK, 25), (STRONG, 25),
                      (PLUS, 25), (MINUS, 25), (midpoint_counts(*OTHER), 25)):
        interval = learn(y, budget)
        print("Reference", y[:2], "RMS", budget, "strength", tuple(map(float, interval)),
              "midpoint at 0.05 drift", locate(TARGET, interval, "0.05"))
    for y, (reference, disputed) in zip((WEAK, STRONG), DRIFT):
        print("Beat fits at drift", float(abs(reference[1]-disputed[1])),
              "RMS below", float(error(reference, y)), float(error(disputed, TARGET)))
    for (i, row), bound in certify().items():
        print("Model", i, "cut", CUT[row], "lower bound (rounded)", round(float(bound), 3))

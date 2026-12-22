# SPDX-License-Identifier: GPL-3.0-only
"""Study 3i. Choose extra frames on a stored note in two stages."""

from bisect import bisect_right
from math import floor, isfinite, log, sqrt

from adaptive_scores import FIRST, SECOND
from contact import readings
from dominance import combine, dot, norm
from joint_press import MAX_MS, MIN_MS, OLD, PER_MS, fit, free, free_bounds
from phase import PHASES, coefficients
from press_duration import CLIPS, FULL, NOISE, Q, box, damped, gain, predict, report, verify

PILOT = (22686, 24050)
CUTS = (-944, -904, -860, -815, -750)
STARTS = (0, 4, 8, 12, 15, 20)
COMMON = (226, 295, 13194, 13195, 13235, 13236, 22686,
          23599, 23612, 23613, 24035, 24049, 24050)
NEAR = (22889, 22904, 22944, 22958, 22999, 23013, 23053, 23067, 23108, 23122,
        23162, 23176, 23217, 23231, 23271, 23285, 23326, 23340, 23380, 23395,
        23435, 23449, 23490, 23504, 23544, 23558, 23653, 23667, 23708, 23722,
        23762, 23776, 23817)
TESTS = ((1.8, 16, FIRST), (4, 17.8, SECOND))


def frames(index):
    start = STARTS[index]
    return COMMON+NEAR[start:start+13]


def branch(early, late):
    """Index of the set to request after the two pilot readings."""
    if not isfinite(early) or not isfinite(late):
        raise ValueError("supply two finite pilot readings")
    return bisect_right(CUTS, late-1.14*early)


def choose(early, late):
    """Return all 26 frame indices, including the two pilot frames."""
    return frames(branch(early, late))


def estimate(values):
    """Use raw signed reports keyed by frame, with error at most 7 each."""
    chosen = set(choose(*(values[i] for i in PILOT)))
    if not all(isfinite(values[i]) for i in chosen):
        raise ValueError("supply finite readings at the chosen frames")
    for (_, _, tests), result in zip(TESTS, (8, 9.8)):
        for cap, raw in tests:
            if raw.keys() <= chosen:
                value = sum(w*values[i] for i, w in raw.items())/sum(map(abs, raw.values()))
                if value > cap+NOISE:
                    return result
    return 12


def twenty_six(read):
    """Ask for the pilots first, reusing those exact replies in the scores."""
    data = {i: read(i) for i in PILOT}
    chosen = choose(*(data[i] for i in PILOT))
    for i in chosen:
        if i not in data:
            data[i] = read(i)
    return estimate(data)


def weights(raw, chosen):
    size = sum(map(abs, raw.values()))
    return tuple((chosen.index(i), w/size) for i, w in raw.items())


def negative(w):
    return tuple((i, -v) for i, v in w)


def check(test):
    """Prove all long ceilings, then check short coverage on each branch."""
    short, long, tests = test
    full = COMMON+NEAR
    upper = [(negative(weights(raw, full)), -cap) for cap, raw in tests]
    yield verify(long, 20, upper, require_all=True, frames=full)
    for j in range(len(STARTS)):
        chosen = frames(j)
        rules = [(weights(raw, chosen), cap+2*NOISE)
                 for cap, raw in tests if raw.keys() <= set(chosen)]
        # If the entire rectangle would send even a noisy report elsewhere,
        # the tests on this branch need not catch it.
        pilot = ((chosen.index(PILOT[0]), -1.14), (chosen.index(PILOT[1]), 1.))
        if j:
            rules.append((negative(pilot), -CUTS[j-1]+2.14*NOISE))
        if j < len(CUTS):
            rules.append((pilot, CUTS[j]+2.14*NOISE))
        yield verify(0, short, rules, frames=chosen)


# A second strategy for much cleaner reports. Times and losses in ms.
EARLY = (192, 201, 224, 233, 14345, 15313, 15413, 17463)
LATE = 24050
START, END = 954, 992
LOSS_RATE = -.048*log(Q)
FINE = 1/16
TIME_ERROR, LOSS_ERROR = .032, .026


def string_a(i):
    a, b, _, _, e, f, _, _ = free(i)
    return a, b, 0, 0, e, f, 0, 0


def strength(i):
    """Lower bound on the absolute contribution of undamped A."""
    lo, hi = free_bounds(i)
    return max(0., lo, -hi)


def target(midpoint, exact):
    """Select the last frame using the first nine answers and old data."""
    tick = midpoint*PER_MS
    if exact:
        # The two bracketing frames include one with amplitude above 53.
        j = floor(tick)
        return min((i for i in (j, j+1) if strength(i) >= 53),
                   key=lambda i: (abs(i-tick), i))
    # Take the strongest guaranteed A in a slightly earlier window.
    last = floor(tick)+3
    return max(range(last-7, last+1), key=strength)


def duration(loss, u):
    """Largest duration with this accumulated loss at offset u."""
    extra = max(0., loss-max(0., u))
    h = abs(u)
    return 2*h+4*(extra+sqrt(extra*(extra+h)))


def ten(read, *, exact=False):
    """Return midpoint estimate, last frame and duration interval in ms.

    read(i) supplies a signed value at frame i with absolute error at most
    1/16 count, or an unrounded value if exact. The example PCM clips do
    not have this precision. Inputs must be consistent with the old data.
    """
    c, _, _ = fit([free(i) for i in EARLY], [read(i) for i in EARLY])

    def loss(i):
        factor = 1+(read(i)-dot(free(i), c))/dot(string_a(i), c)
        return -log(factor)/LOSS_RATE

    mid = min(END, max(START, LATE/PER_MS-loss(LATE)))
    i = target(mid, exact)
    u, observed = i/PER_MS-mid, loss(i)
    if exact:
        # Treat differences below this numerical tolerance as equality.
        if observed <= max(0., u)+1e-10:
            return mid, i, (0., 2*abs(u))
        w = min(FULL, duration(observed, u))
        return mid, i, (w, w)
    # At the earliest possible midpoint, even the least admissible
    # loss may require a rise. Use the opposite corner for the upper end.
    lo = observed-LOSS_ERROR
    lower = duration(lo, u+TIME_ERROR) if lo > max(0., u+TIME_ERROR) else 0.
    upper = duration(observed+LOSS_ERROR, u-TIME_ERROR)
    return mid, i, (lower, min(FULL, upper))


def check_window():
    """Exclude the two outer parts of the original 800 to 1050 ms window."""
    y = readings(2)

    def visit(a, b, lo, hi, depth):
        if box(a, b, lo, hi, y) is None:
            return 1
        if not depth:
            raise ValueError("unresolved midpoint outside the window")
        if hi-lo > 12*(b-a):
            m = (lo+hi)/2
            return visit(a, b, lo, m, depth-1)+visit(a, b, m, hi, depth-1)
        m = (a+b)/2
        return visit(a, m, lo, hi, depth-1)+visit(m, b, lo, hi, depth-1)

    return visit(MIN_MS, START, 0, FULL, 32), visit(END, MAX_MS, 0, FULL, 32)


def check_precision():
    """Verify the data and design bounds used for the last two readings."""
    _, _, inv = fit([free(i) for i in EARLY], [0.]*8)
    first = START*PER_MS-5
    stop = END*PER_MS+4
    local = range(first, stop)

    def sensitivity(row):
        return sum(map(abs, combine(inv, row)))

    def combined(i, q):
        return 1+sensitivity(damped(i, q))

    def guaranteed(n):
        return min(max(strength(k) for k in range(j, j+n))
                   for j in range(first, stop-n+1))

    if (strength(LATE) < 902 or guaranteed(2) < 53 or guaranteed(8) < 537
            or max(sensitivity(string_a(i)) for i in (*local, LATE)) >= 1
            or max(combined(LATE, q) for q in (.392, 1)) >= 3.33
            or max(combined(i, q) for i in local for q in (.94, 1)) >= 4):
        raise ValueError("unexpected amplitude or extrapolation error")

    def bound(q, amplitude, factor):
        relative = FINE*factor/((amplitude-FINE)*q)
        return -log(1-relative)/LOSS_RATE

    return bound(.392, 902, 3.33), bound(.94, 537, 4)


def hidden():
    """A zero of A that hides a two-frame rise even on the entire note."""
    i = 23442
    c = coefficients(PHASES)
    v = string_a(i)
    k = dot(v, c)/dot(v, v)
    return i/PER_MS, tuple(a-k*b for a, b in zip(c, v))


def fixed_rivals(count):
    """Disjoint sets of frames at which a step and a rise could differ."""
    stride = {27: 33, 432: 2}[count]
    y = readings(2)
    for j in range(count):
        first = 955*PER_MS-(stride-1)//2+j*stride
        t = (first+(stride-1)/2)/PER_MS
        w = (stride+1)/PER_MS
        c, _, _ = fit([damped(i, gain(i, t, 0)) for i in OLD], y)
        yield range(first, first+stride), t, w, c


def main():
    print("Old observations exclude outer rectangles", check_window())
    print("Errors in midpoint and local loss", check_precision())
    zero, adjusted = hidden()
    for t, w, c in [(975.9375, 1., coefficients(PHASES)), (zero, 2/PER_MS, adjusted)]:
        def read(i):
            return predict((i,), t, w, c)[0]

        print("Duration", w, "exact", ten(read, exact=True), "fine", ten(read))
    for count in (27, 432):
        worst = max(norm([x-y for x, y in zip(predict(OLD, t, d, c), readings(2))])/7
                    for _, t, w, c in fixed_rivals(count) for d in (0, w))
        print(count, "disjoint intervals, maximum original RMS", worst)
    for w in CLIPS:
        j = branch(*report(w, PILOT))
        chosen = frames(j)
        print("Clip", w, "branch", j+1,
              "estimate", estimate(dict(zip(chosen, report(w, chosen)))))
    for test in TESTS:
        print("Bands", test[:2], "long and six short checks", tuple(check(test)))


if __name__ == "__main__":
    main()

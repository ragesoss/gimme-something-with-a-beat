# SPDX-License-Identifier: GPL-3.0-only
"""Study 3h. Recover a damper rise duration from zero to twenty ms.

The search covers rectangles of continuous midpoint and duration. All
exclusions use just the 49 original counts and one or more combinations
of the same 26 extra frames. Neither amplitudes nor phases are supplied.
"""

from functools import lru_cache
from math import isfinite, sqrt

from contact import NOMINAL, STRIDE, readings
from dominance import combine, dot, norm
from duration_fits import EXCLUDE, FITS, RIVALS, RULES, WHOLE
from joint_press import (BUDGET, FRAMES, LENGTH, MAX_MS, MIN_MS, OLD, PER_MS,
                         RATE, coordinates, fit, free, limits)
from transfer import samples

FULL = 20
CLIPS = (0, 10, FULL)
NOISE = 7
Q = float(NOMINAL)


def gain(frame, midpoint, width):
    """Extra gain on string A, with midpoint and width in ms."""
    u = frame/PER_MS-midpoint
    if width and abs(u) < width/2:
        u = (u+width/2)**2/(2*width)
    return Q**(u*PER_MS/STRIDE) if u > 0 else 1.


def damped(frame, factor):
    a, b, c, d, e, f, g, h = free(frame)
    return a*factor, b*factor, c, d, e*factor, f*factor, g, h


def predict(frames, midpoint, width, coefficients):
    return tuple(dot(damped(i, gain(i, midpoint, width)), coefficients) for i in frames)


def report(clip, frames=FRAMES):
    start = CLIPS.index(clip)*(LENGTH+RATE//5)
    return samples("03-duration.wav", (start+i for i in frames))


@lru_cache(maxsize=1)
def check_signs():
    """On every chosen frame the freely ringing signal from A is positive."""
    early = [i for i in OLD if i/PER_MS <= MIN_MS-FULL/2]
    c, _, inv = fit([free(i) for i in early], readings(2)[:len(early)])
    lower = []
    for i in FRAMES:
        a, b, _, _, e, f, _, _ = free(i)
        v = (a, b, 0, 0, e, f, 0, 0)
        lower.append(dot(v, c)-BUDGET*norm(combine(inv, v)))
    if min(lower) <= 0:
        raise ValueError("the one-sided gain bounds need positive A")
    return min(lower)


def box(a, b, lo, hi, y):
    """A lower bound for any score in one rectangle, or no old-data fit.

    For fixed coefficients the gain is nondecreasing with midpoint and
    nonincreasing with width. The opposite corners bound all its changes.
    """
    check_signs()
    caps = limits()
    mid, width = (a+b)/2, (lo+hi)/2

    def entry(i):
        q = gain(i, mid, width)
        down = (q-gain(i, a, hi))*caps[i]
        up = (gain(i, b, lo)-q)*caps[i]
        return damped(i, q), down, up

    rows, down, up = zip(*(entry(i) for i in OLD))
    budget = BUDGET+norm(list(map(max, down, up)))
    c, residual, inv = fit(rows, y)
    if residual > budget:
        return None
    radius = sqrt(budget**2-residual**2)
    basis = coordinates(inv)
    z, decrease, increase = zip(*(entry(i) for i in FRAMES))
    m = tuple(dot(v, c) for v in z)
    vectors = tuple(combine(basis, v) for v in z)

    def lower(weights):
        value = score(weights, m)
        joint = combine([vectors[i] for i, _ in weights], [w for _, w in weights])
        change = sum(w*decrease[i] if w > 0 else -w*increase[i] for i, w in weights)
        return value-radius*norm(joint)-change

    return lower


def normalise(raw):
    size = sum(map(abs, raw.values()))
    if not size or not all(0 <= i < len(FRAMES) for i in raw):
        raise ValueError("invalid score")
    return tuple((i, w/size) for i, w in raw.items())


def score(weights, values):
    return sum(w*values[i] for i, w in weights)


def verify(lo, hi, rules, *, require_all=False):
    """On every old-data fit in the band, prove some or all scores > cuts."""
    if not 0 <= lo <= hi <= FULL or not rules:
        raise ValueError("choose a duration band and scores")
    y = readings(2)

    def visit(a, b, l, h, pending, depth):
        lower = box(a, b, l, h, y)
        if lower is None:
            return 1
        remaining = []
        for weights, cut in pending:
            if lower(weights) > cut+1e-6:
                if not require_all:
                    return 1
            else:
                remaining.append((weights, cut))
        if not remaining:
            return 1
        if not depth:
            raise ValueError(f"unresolved midpoint {a} to {b}, duration {l} to {h}")
        # The exponent is more sensitive to timing than to width.
        if h-l > 12*(b-a):
            m = (l+h)/2
            return (visit(a, b, l, m, remaining, depth-1)
                    +visit(a, b, m, h, remaining, depth-1))
        m = (a+b)/2
        return (visit(a, m, l, h, remaining, depth-1)
                +visit(m, b, l, h, remaining, depth-1))

    return visit(MIN_MS, MAX_MS, lo, hi, rules, 48)


def bands():
    """Separate widths <=2 from >=17, then <=3 from >=19, with noise."""
    for idx, (short, long) in enumerate(((2, 17), (3, 19)), 1):
        above, below = [], []
        for rule in RULES:
            weights = normalise(rule[0])
            above.append((weights, rule[idx]+2*NOISE))
            below.append((tuple((i, -w) for i, w in weights), -rule[idx]))
        yield verify(0, short, above), verify(long, FULL, below, require_all=True)


def estimate(values):
    """Duration in ms with worst error 8.5 ms for admissible ±7 reports.

    Supply real readings in FRAMES order. The guarantee is conditional on
    the same old counts, not a test for consistency of arbitrary inputs.
    """
    if len(values) != len(FRAMES) or not all(map(isfinite, values)):
        raise ValueError("supply all 26 finite readings")
    for idx, result in ((1, 8.5), (2, 10.5)):
        if any(score(normalise(rule[0]), values) > rule[idx]+NOISE for rule in RULES):
            return result
    return 11.5


def errors(t, w, c, values, frames=FRAMES):
    old = predict(OLD, t, w, c)
    rms = norm([v-y for v, y in zip(old, readings(2))])/7
    extra = max(abs(v-y) for v, y in zip(predict(frames, t, w, c), values, strict=True))
    return rms, extra


def common_report(frames=FRAMES, rivals=RIVALS):
    """One possible real answer under either history."""
    x, y = (predict(frames, *rival) for rival in rivals)
    return tuple((a+b)/2 for a, b in zip(x, y))


def ranges(clip, noise):
    """Inner and outer duration intervals for the data of a listening clip."""
    parts = FITS[clip, noise]
    left, right = 0, FULL
    for lo, hi, _ in EXCLUDE[clip, noise]:
        if lo == 0:
            left = hi
        elif hi == FULL:
            right = lo
        else:
            raise ValueError("exclusion must reach an end")
    return (parts[0][0], parts[-1][1]), (left, right)


def check_clip(clip, noise):
    """Prove both the inner coverage and the outer exclusions."""
    values = report(clip)
    if report(clip, OLD) != readings(2):
        raise ValueError("expected the same original observations")

    # Each prediction moves monotonically with duration for fixed t,c.
    # Check the worst componentwise residuals together, even if they
    # occur at different endpoints.
    (start, stop), (left, right) = ranges(clip, noise)
    if not 0 <= left <= start <= stop <= right <= FULL:
        raise ValueError("inconsistent ranges")
    for lo, hi, t, c in FITS[clip, noise]:
        if lo != start or lo > hi or not MIN_MS <= t <= MAX_MS:
            raise ValueError("gap or invalid fit")
        for frames, data, size, cap in ((OLD, readings(2), norm, BUDGET),
                                       (FRAMES, values, max, noise)):
            x, z = [predict(frames, t, w, c) for w in (lo, hi)]
            worst = [max(abs(a-v), abs(b-v)) for a, b, v in zip(x, z, data)]
            if size(worst) >= cap:
                raise ValueError("inner interval lacks a witness")
        start = hi
    total = 0
    for lo, hi, raw in EXCLUDE[clip, noise]:
        rules = [(w, score(w, values)+noise) for w in map(normalise, raw)]
        total += verify(lo, hi, rules)
    return total


def main():
    print("Probe frames", FRAMES)
    for clip, noise in FITS:
        count = check_clip(clip, noise)
        print("Duration", clip, "noise", noise, "inner and outer", ranges(clip, noise),
              "rectangles", count)
    print("Common report, estimate", estimate(common_report()))
    for rivals, frames in ((RIVALS, FRAMES), (WHOLE, range(LENGTH))):
        values = common_report(frames, rivals)
        for rival in rivals:
            print(len(frames), "frames, duration", rival[1], "old RMS and maximum extra error",
                  errors(*rival, values, frames))
    print("Short and long rectangles for both tests", list(bands()))


if __name__ == "__main__":
    main()

# SPDX-License-Identifier: GPL-3.0-only
"""Study 3l. Choose eight more readings after two, with seven counts of noise."""

from bisect import bisect_right
import json
from math import isfinite
from pathlib import Path

from press_duration import CLIPS, FULL, NOISE, report, verify


def load():
    text = Path(__file__).with_name("choose_scores.js").read_text(encoding="utf-8")
    return json.loads(text.split("const pressChoices = ", 1)[1].strip().removesuffix(";"))


TABLE = load()
PILOT = tuple(TABLE["pilot"])
CUTS = tuple(TABLE["cuts"])
PLANS = TABLE["plans"]
BANDS = ((1.5, 16), (4, 17.5))
SCALE = 10**7


def branch(early, late):
    """Zero-based plan index. At a cut, take the plan on the right."""
    if not isfinite(early) or not isfinite(late):
        raise ValueError("supply two finite pilot readings")
    return bisect_right(CUTS, (10*late-11*early)/10)


def frames(index):
    return PILOT+tuple(PLANS[index][0])


def size(weights):
    return sum(map(abs, weights))


def passes(rows, values):
    for cap, _, weights in rows:
        value = sum(w*x for w, x in zip(weights, values, strict=True))
        if value > cap+NOISE*size(weights):
            return True
    return False


def ten(read):
    """Call read(frame) exactly ten times on a stored note. Return ms."""
    first = tuple(read(i) for i in PILOT)
    extra, test1, test2 = PLANS[branch(*first)]
    values = first+tuple(read(i) for i in extra)
    if not all(map(isfinite, values)):
        raise ValueError("supply finite readings")
    if passes(test1, values):
        return 8
    return 9.5 if passes(test2, values) else 12


def short_rules(index, rows):
    """Sufficient inequalities for a pass, or for ruling out this plan."""
    # The observed contrast Q = p.y lies between the neighbouring cuts.
    # Write w.y = (w+h*p).y - h*Q. Bound the noise on the first term
    # jointly, then take the worse end of the interval for h*Q.
    lo = CUTS[index-1] if index else None
    hi = CUTS[index] if index < len(CUTS) else None
    for cap, h, weights in rows:
        v = list(weights)
        v[0] -= 1.1*h
        v[1] += h
        edge = hi if h > 0 else lo
        if h and edge is None:
            raise ValueError("unbounded contrast on this side")
        cut = cap+NOISE*(size(weights)+size(v))+(h*edge if h else 0)
        yield tuple((i, a/SCALE) for i, a in enumerate(v) if a), cut/SCALE
    # Impossible even with seven counts of error on each pilot.
    if lo is not None:
        yield ((0, 1.1), (1, -1)), -lo+2.1*NOISE
    if hi is not None:
        yield ((0, -1.1), (1, 1)), hi+2.1*NOISE


def check(test):
    """Bound every short case on its plan and every long case on all plans."""
    short, long = BANDS[test]
    union = sorted({i for j in range(len(PLANS)) for i in frames(j)})
    pos = {i: j for j, i in enumerate(union)}
    above, below = [], []
    for j, plan in enumerate(PLANS):
        chosen = frames(j)
        rows = plan[test+1]
        rules = list(short_rules(j, rows))
        above.append(verify(0, short, rules, frames=chosen, width_factor=120 if test == 0 else 18))
        for cap, _, weights in rows:
            # Negate to check each upper bound with the same lower-bound code.
            negative = tuple((pos[i], -a/SCALE) for i, a in zip(chosen, weights, strict=True) if a)
            below.append((negative, -cap/SCALE))
    return above, verify(long, FULL, below, frames=union, require_all=True)


if __name__ == "__main__":
    for width in CLIPS:
        values = report(width, PILOT)
        chosen = frames(branch(*values))
        data = dict(zip(chosen, report(width, chosen)))
        print(f"{width} ms gives {ten(data.__getitem__)} ms on {chosen}", flush=True)
    for n, (short, long) in enumerate(BANDS):
        counts, total = check(n)
        print(f"Through {short} ms, {sum(counts)} rectangles across {len(counts)} plans. "
              f"From {long} ms, {total} rectangles.", flush=True)

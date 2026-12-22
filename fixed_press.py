# SPDX-License-Identifier: GPL-3.0-only
"""Study 3j. Fix all 26 measurements before seeing any new answers."""

from functools import lru_cache
import json
from math import isfinite
from pathlib import Path

from adaptive_press import negative, weights
from contact import readings
from dominance import norm
from fixed_scores import FIRST, SECOND
from joint_press import BUDGET, LENGTH, MAX_MS, MIN_MS, OLD, free
from press_duration import CLIPS, FULL, NOISE, gain, predict, report, score, verify

FRAMES = (622, 13522, 22904, 22958, 23013, 23067, 23122, 23176, 23231,
          23286, 23340, 23395, 23449, 23490, 23504, 23558, 23599, 23613,
          23653, 23667, 23708, 23722, 23762, 23776, 24035, 24213)
TESTS = ((1.5, 16, FIRST), (4, 17.5, SECOND))
RISE = 16.001


def rules(rows):
    return [(weights(raw, FRAMES), cap) for cap, raw in rows]


def estimate(values):
    """Duration in ms given reports within seven counts in FRAMES order."""
    if len(values) != len(FRAMES) or not all(map(isfinite, values)):
        raise ValueError("supply 26 finite readings")
    left = 0
    for short, long, rows in TESTS:
        if any(score(w, values) > cap+NOISE for w, cap in rules(rows)):
            return (left+long)/2
        left = short
    return (left+FULL)/2


def check(test):
    """Prove that short presses pass and long presses fail, even with noise."""
    short, long, rows = test
    above = [(w, cap+2*NOISE) for w, cap in rules(rows)]
    below = [(negative(w), -cap) for w, cap in rules(rows)]
    # Near the hardest gaps some readings miss the entire short rise.
    # Refine time first there. Both dimensions still cover closed intervals.
    return (verify(0, short, above, frames=FRAMES, width_factor=6000),
            verify(long, FULL, below, frames=FRAMES, require_all=True))


def read_pairs(filename, name, parse_float=float):
    """Load a player table, optionally keeping the decimal inputs exact."""
    text = Path(__file__).with_name(filename).read_text(encoding="utf-8")
    data = text.split(f"const {name} = ", 1)[1].strip().removesuffix(";")
    width = parse_float(str(RISE))
    for (t, a), (s, b) in json.loads(data, parse_float=parse_float):
        yield (t, 0, a), (s, width, b)


def rivals():
    """Read the same synthetic examples used by the offline player."""
    yield from read_pairs("fixed_rivals.js", "fixedRivals")


def check_pair(pair):
    y = readings(2)
    for t, w, c in pair:
        if not MIN_MS <= t <= MAX_MS or not 0 <= w <= FULL or len(c) != 8:
            raise ValueError("invalid rival")
        residual = norm([x-z for x, z in zip(predict(OLD, t, w, c), y)])
        if not residual < BUDGET-1e-6:
            raise ValueError("rival outside the original error allowance")
    if pair[1][1]-pair[0][1] <= 16:
        raise ValueError("durations too close")


def distinguishing(frames, pair):
    """Which readings make the two intervals of possible reports disjoint?"""
    (t, w, a), (s, v, b) = pair
    diff = [x-y for x, y in zip(a, b)]
    for i, (x, y, p, q, z, r, u, h) in frames:
        # Reuse the free quadratures across pairs and subtract B first.
        gap = p*diff[2]+q*diff[3]+u*diff[6]+h*diff[7]
        gap += gain(i, t, w)*(x*a[0]+y*a[1]+z*a[4]+r*a[5])
        gap -= gain(i, s, v)*(x*b[0]+y*b[1]+z*b[4]+r*b[5])
        if abs(abs(gap)-2*NOISE) < 1e-6:
            raise ValueError("unresolved comparison near fourteen counts")
        if abs(gap) > 2*NOISE:
            yield i


def supports():
    frames = tuple((i, free(i)) for i in range(LENGTH))
    for pair in rivals():
        check_pair(pair)
        yield frozenset(distinguishing(frames, pair))


def cover(sets):
    """Smallest set of frames meeting every given set, by exact recursion."""
    # A frame covering a subset of another frame's pairs can be replaced.
    columns = {}
    for j, group in enumerate(sets):
        for i in group:
            columns.setdefault(i, set()).add(j)
    representatives = {frozenset(js): i for i, js in columns.items()}
    maximal = {js: i for js, i in representatives.items()
               if not any(js < other for other in representatives)}
    choices = [tuple(js for js in maximal if j in js) for j in range(len(sets))]

    @lru_cache(maxsize=None)
    def solve(left):
        if not left:
            return ()
        j = min(left, key=lambda k: len(choices[k]))
        return min(((maximal[js], *solve(left-js)) for js in choices[j]), key=len)

    return solve(frozenset(range(len(sets))))


def main():
    print("Fixed frames", FRAMES)
    for w in CLIPS:
        print("Duration", w, "estimate", estimate(report(w, FRAMES)))
    groups = tuple(supports())
    print("Minimum readings to distinguish", len(groups), "pairs", len(cover(groups)))
    print("Frames needed individually", sum(any(g.intersection(FRAMES) == {i}
                                                for g in groups) for i in FRAMES))
    for test in TESTS:
        print("Through", test[0], "from", test[1], "short and long rectangles", check(test))


if __name__ == "__main__":
    main()

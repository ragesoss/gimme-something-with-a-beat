# SPDX-License-Identifier: GPL-3.0-only
"""Study 3k. A finite obstruction to every fixed schedule of 25 readings."""

from fractions import Fraction
from functools import lru_cache
from itertools import islice

from fixed_press import FRAMES, read_pairs
from press_bounds import supports

BASE = 40
TRIAL = (5367, 10194, 22902, 22970, 23011, 23080, 23133, 23189, 23243,
         23283, 23337, 23395, 23447, 23488, 23505, 23527, 23557, 23581,
         23610, 23638, 23665, 23708, 23722, 23775, 24267)


def pairs():
    # Use the first 40 rows of Study 3j. Its last row was for the
    # omission exercise. The next 54 have their own numbering here.
    yield from islice(read_pairs("fixed_rivals.js", "fixedRivals", Fraction), BASE)
    yield from read_pairs("minimum_rivals.js", "minimumRivals", Fraction)


def patterns(groups):
    """Group frames by the set of pairs they distinguish."""
    columns = {}
    for j, group in enumerate(groups):
        for i in group:
            columns.setdefault(i, set()).add(j)
    frames = {}
    for i, js in columns.items():
        frames.setdefault(frozenset(js), set()).add(i)
    return frames


def covers(columns, count):
    """All minimum covers using inclusion-maximal patterns, without order."""
    largest = [p for p in columns if not any(p < q for q in columns)]
    choices = [[p for p in largest if j in p] for j in range(count)]

    @lru_cache(maxsize=None)
    def search(left):
        if not left:
            return {frozenset()}
        j = min(left, key=lambda k: len(choices[k]))
        plans = {rest | {p} for p in choices[j] for rest in search(left-p)}
        size = min(map(len, plans))
        return {plan for plan in plans if len(plan) == size}

    return search(frozenset(range(count)))


def slots(plan, columns):
    """Restore every possible original frame behind each maximal pattern."""
    for p in plan:
        private = p.difference(*(plan-{p}))
        if not private:
            raise ValueError("redundant pattern in a minimum cover")
        yield frozenset(i for q, frames in columns.items() if private <= q <= p
                        for i in frames)


def narrow(options, groups):
    """Apply necessary conditions until a contradiction or no more changes."""
    remaining = list(options)
    changed = True
    while changed:
        changed = False
        for group in groups:
            owner = None
            for k, frames in enumerate(remaining):
                if not frames.isdisjoint(group):
                    if owner is not None:
                        break  # More than one slot could distinguish this pair.
                    owner = k
            else:
                if owner is None:
                    return None
                allowed = remaining[owner] & group
                if len(allowed) < len(remaining[owner]):
                    remaining[owner] = allowed
                    changed = True
    return tuple(remaining)


def verify(groups):
    """Prove a lower bound of 26 and check both finite schedule examples."""
    if len(groups) != 94:
        raise ValueError("expected all 94 pairs")
    if not all(g.intersection(FRAMES) for g in groups):
        raise ValueError("the 26 readings missed a pair")
    misses = [j for j, g in enumerate(groups, 1) if g.isdisjoint(TRIAL)]
    if misses != [94]:
        raise ValueError("expected the trial schedule to miss only the last pair")
    columns = patterns(groups[:BASE])
    plans = covers(columns, BASE)
    if not plans or any(len(p) != 25 for p in plans):
        raise ValueError("expected a minimum of 25 for the first forty pairs")
    options = [tuple(slots(p, columns)) for p in plans]
    counts = [len(options)]
    for stop in (50, 60, 70, 80, 90, 93, 94):
        options = [q for old in options if (q := narrow(old, groups[:stop])) is not None]
        counts.append(len(options))
    if options:
        raise ValueError("an unresolved choice of 25 remains")
    return counts


if __name__ == "__main__":
    print("Surviving covers at 40, 50, 60, 70, 80, 90, 93 and 94 pairs")
    print(verify(supports(pairs())))

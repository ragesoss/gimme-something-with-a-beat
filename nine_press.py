# SPDX-License-Identifier: GPL-3.0-only
"""Study 3m. One choice between the second and third of nine readings."""

from fractions import Fraction

import choose_press as previous
from contact import readings
from press_bounds import marked
from press_duration import CLIPS, report

TABLE = previous.load("nine_scores.js", "nineChoices")
PILOT = tuple(TABLE["pilot"])
SIXTH = 5  # zero-based
OUTSIDE = 23310


def choose(early, late):
    """All nine frames in request order, starting with the two pilots."""
    return previous.frames(previous.branch(early, late, TABLE), TABLE)


def nine(read):
    """Read nine signed samples on demand. Return the estimate in ms."""
    return previous.estimate(read, TABLE)


def pool(table):
    return frozenset(i for extra, _, _ in table["plans"] for i in extra)


def rivals():
    """Each pair shares its pilot replies. Different pairs may differ."""
    rows = previous.load("nine_rivals.js", "nineRivals", Fraction)
    for pilots, (t, a), (s, b) in rows:
        yield pilots, (t, 0, a), (s, Fraction(16001, 1000), b)


def separating():
    """Check the common route and classify every frame of the stored note."""
    old = readings(2)
    for j, (pilots, step, rise) in enumerate(rivals(), 1):
        if previous.branch(*pilots, table=TABLE) != SIXTH:
            raise ValueError("expected plan 6")
        shared = list(zip(PILOT, pilots, strict=True))
        if j == 8:
            shared.extend([(23285, 1987), (OUTSIDE, -918)])
        yield marked((step, rise), old, shared=shared)


def check_pool():
    """Any one fixed selection for plan 6 needs seven frames from this pool."""
    if PILOT != previous.PILOT:
        raise ValueError("the two studies must share their pilot frames")
    candidates = pool(TABLE) | pool(previous.TABLE)
    extra = TABLE["plans"][SIXTH][0]
    *groups, eighth = separating()
    if not eighth.intersection(extra):
        raise ValueError("plan 6 must separate the eighth pair too")
    used = set()
    for frame, group in zip(extra, groups, strict=True):
        choices = group & candidates
        if frame not in choices or used & choices:
            raise ValueError("expected disjoint sets, one for each reading")
        used.update(choices)
    return tuple(groups)


if __name__ == "__main__":
    for width in CLIPS:
        print(f"{width} ms gives {nine(lambda i: report(width, (i,))[0])} ms")
    groups = check_pool()
    frames = pool(TABLE) | pool(previous.TABLE)
    print(f"Plan 6, disjoint choices among {len(frames)} frames")
    for j, group in enumerate(groups, 1):
        print(j, sorted(group & frames))
    print(f"Outside the pool, frame {OUTSIDE} separates pairs",
          [j for j, group in enumerate(groups, 1) if OUTSIDE in group])
    for n, (short, long) in enumerate(previous.BANDS):
        counts, total = previous.check(n, TABLE)
        print(f"Through {short} ms, {sum(counts)} rectangles across {len(counts)} plans. "
              f"From {long} ms, {total} rectangles.")

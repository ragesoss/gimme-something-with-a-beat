# SPDX-License-Identifier: GPL-3.0-only
"""Study 6a. An independent extension of the bass-position puzzle in Seven Beats."""

from collections import defaultdict
from itertools import product

BEATS = range(1, 8)
BITS = (0, 1)
REQUESTS = {
    "repeat": lambda x, y: 2*x-y,
    "earlier": lambda x, y: -y,
    "later": lambda x, y: 2*y,
}


def beat(a, shift):
    return 1+(a-1+shift) % 7


def read(a, b, c):
    """Bob takes the two-beat move in C. Return Alice, Bob and both delays."""
    if any(type(i) is not int or i not in BEATS for i in (a, b, c)):
        raise ValueError("supply three beats numbered one through seven")
    y, v = divmod((c-a) % 7, 2)
    x, u = divmod((b-a+y) % 7, 2)
    if max(x, y) > 1:
        return None
    return x, y, u, v


def histories(request=None):
    """Group complete histories by what the listener gets to hear."""
    rows = defaultdict(set)
    for a, x, y, u in product(BEATS, BITS, BITS, BITS):
        b = beat(a, 2*x-y+u)
        if request is None:
            rows[a, b].add((x, y, u))
            continue
        for v in BITS:
            c = beat(a, REQUESTS[request](x, y)+v)
            rows[a, b, c].add((x, y, u, v))
    return dict(rows)


def ambiguous(rows):
    """Two explanations matter only if they disagree on who moved."""
    return sum(len({row[:2] for row in group}) > 1 for group in rows.values())


if __name__ == "__main__":
    pair = histories()
    print("Two bars", len(pair), "possible, of which", ambiguous(pair), "ambiguous")
    for request in REQUESTS:
        rows = histories(request)
        print(request, len(rows), "possible, of which", ambiguous(rows), "ambiguous")
    for c in BEATS:
        print("6 1", c, read(6, 1, c))

# SPDX-License-Identifier: GPL-3.0-only
"""Study 0a. Exact hit counts on an unmarked circle and next-pulse forecasts."""

import argparse
from collections import defaultdict
from itertools import combinations


REVERSALS = ("x...xx.xxx..", "x...x..xxx.x")


def sparse_pair(n):
    """Reverse three different gaps whose largest is as small as possible."""
    if n < 6:
        raise ValueError("three distinct gaps need at least six pulses")
    b = (n + 2) // 3
    short = n // 3 - 1
    gaps = short, n - short - b - 1, b + 1
    return tuple("".join("x" + "." * (g - 1) for g in row)
                 for row in (gaps, gaps[::-1]))


def switch_pair(n):
    """Use the sparse pair on half the circle as instructions to toggle."""
    if n < 12 or n % 2:
        raise ValueError("choose an even length of at least twelve")

    def follow(changes):
        hit = False
        for change in changes * 2:
            hit ^= change == "x"
            yield "x" if hit else "."

    return tuple("".join(follow(s)) for s in sparse_pair(n // 2))


def continuations(loop, length):
    """Map each recent history to every possible next symbol, including wraparound."""
    if not loop or not 0 <= length <= len(loop):
        raise ValueError("choose a history between zero and one full loop")
    choices = defaultdict(set)
    twice = loop * 2
    for i in range(len(loop)):
        choices[twice[i:i + length]].add(twice[i + length])
    return dict(choices)


def memory(loop):
    """Minimum history for a deterministic forecast at every phase of a known loop."""
    return next(k for k in range(len(loop))
                if all(len(v) == 1 for v in continuations(loop, k).values()))


def necklaces(n):
    """Generate one integer per rotation class, including shorter periods.

    Extend the current prefix by repeating its period or making the next
    bit larger and starting a new period. Only full repeats close the circle.
    """
    if n < 1:
        raise ValueError("expected a positive length")
    bits = [0] * (n + 1)

    def extend(i, period, word):
        if i > n:
            if n % period == 0:
                yield word
            return
        bit = bits[i] = bits[i - period]
        yield from extend(i + 1, period, word | (bit << (i - 1)))
        if bit == 0:
            bits[i] = 1
            yield from extend(i + 1, i, word | (1 << (i - 1)))

    yield from extend(1, 1, 0)


def count(word, n, shape):
    """Count starts of an anchored shape (first offset 0), bit 0 first."""
    twice = word | (word << n)
    starts = word
    for offset in shape[1:]:
        starts &= twice >> offset
    return starts.bit_count()


def shapes(width, order):
    """Offsets using both ends of this window, with no tests on the other pulses."""
    if width == 1:
        yield (0,)
        return
    for k in range(2, min(width, order) + 1):
        for inner in combinations(range(1, width - 1), k - 2):
            yield (0, *inner, width - 1)


def partitions(n, order=4):
    """Yield (width, number of distinct reports, still ambiguous groups).

    Split groups on one count at a time. A singleton never needs another
    comparison. Stop as soon as every loop is identified.
    """
    if not 1 <= order <= 4:
        raise ValueError("choose a shape order from one through four")
    groups = [list(necklaces(n))]
    reports = 1
    for width in range(1, n + 1):
        for shape in shapes(width, order):
            remaining = []
            for group in groups:
                buckets = defaultdict(list)
                for word in group:
                    buckets[count(word, n, shape)].append(word)
                reports += len(buckets) - 1
                remaining.extend(v for v in buckets.values() if len(v) > 1)
            groups = remaining
            if not groups:
                break
        yield width, reports, groups
        if not groups:
            return


def all_offsets(n, order):
    """Return the final report count and ties without a window restriction."""
    for width, reports, groups in partitions(n, order):
        if width == n or not groups:
            return reports, groups


def fourth_width(n):
    """First give the listener all triples. Return tied pairs and extra reach."""
    _, groups = all_offsets(n, 3)
    pairs = [p for group in groups for p in combinations(group, 2)]
    initial = len(pairs)
    if not initial:
        return 0, 0
    for width in range(4, n + 1):
        for a, b in combinations(range(1, width - 1), 2):
            shape = (0, a, b, width - 1)
            pairs = [(x, y) for x, y in pairs if count(x, n, shape) == count(y, n, shape)]
            if not pairs:
                return initial, width
    raise RuntimeError(f"unresolved at {n} pulses")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, default=16,
                        help="last length to enumerate, with exponential cost")
    parser.add_argument("--triples-first", action="store_true",
                        help="give all triples, then vary only the four-hit width")
    args = parser.parse_args()
    if args.through < 6:
        parser.error("choose at least six pulses")
    if args.triples_first:
        print(" n    tied pairs    four-hit width (0 if unnecessary)")
        for n in range(6, args.through + 1):
            pairs, width = fourth_width(n)
            print(f"{n:2} {pairs:10} {width:14}", flush=True)
        return
    print("12 pulses, all offsets")
    for order in (2, 3, 4):
        reports, groups = all_offsets(12, order)
        print(f"up to {order} hits: {reports} reports, {len(groups)} ambiguous groups")
    for loop in REVERSALS:
        print(loop, "history needed:", memory(loop), "next after x...x:",
              *continuations(loop, 5)["x...x"])
    print(" n    loops   first unique width   floor(2n/3)")
    for n in range(6, args.through + 1):
        for width, reports, groups in partitions(n):
            if not groups:
                print(f"{n:2} {reports:8} {width:13} {2*n//3:16}", flush=True)
                break
        else:
            raise RuntimeError(f"unresolved at {n} pulses")


if __name__ == "__main__":
    main()

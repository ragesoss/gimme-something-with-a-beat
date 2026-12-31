# SPDX-License-Identifier: GPL-3.0-only
"""Rhythm studies. Count hits or switch flips on a circle and forecast the next pulse."""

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


def change_pair(n):
    """Hard even-hit examples. Attack at every change of the three-hit pattern."""
    if n < 6 or n % 2:
        raise ValueError("choose an even length of at least six")
    if n == 6:
        # At six the two three-hit patterns are complements up to rotation.
        return "...x.x", "..x..x"
    return tuple("".join("x" if a != b else "." for a, b in zip(s, s[1:] + s[:1]))
                 for s in sparse_pair(n))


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


def parity_count(word, n, offsets):
    """How many cyclic starts give an odd number of hits among the offsets?"""
    twice = word | (word << n)
    starts = 0
    for offset in offsets:
        starts ^= twice >> offset
    return (starts & ((1 << n) - 1)).bit_count()


def intervals(width):
    """One or two runs of selected pulses, using both ends of the window."""
    yield tuple(range(width))
    for stop, start in combinations(range(1, width), 2):
        yield (*range(stop), *range(start, width))


def partitions(n, order=4):
    """Yield (width, number of distinct reports, still ambiguous groups)."""
    if not 1 <= order <= 4:
        raise ValueError("choose a shape order from one through four")
    return _partitions(n, lambda width: shapes(width, order), count)


def _partitions(n, masks, measure):
    """Refine remaining ties one count at a time. Singletons stay separate."""
    groups = [list(necklaces(n))]
    reports = 1
    for width in range(1, n + 1):
        for shape in masks(width):
            remaining = []
            for group in groups:
                buckets = defaultdict(list)
                for word in group:
                    buckets[measure(word, n, shape)].append(word)
                reports += len(buckets) - 1
                remaining.extend(v for v in buckets.values() if len(v) > 1)
            groups = remaining
            if not groups:
                break
        yield width, reports, groups
        if not groups:
            return


def parity_partitions(n):
    """Refine rotation classes by tallies on one or two stretches."""
    return _partitions(n, intervals, parity_count)


def parity_widths(n):
    """First sufficient widths for even and odd hit totals, respectively."""
    result = [None, None]
    for width, _, groups in parity_partitions(n):
        # Width one gives the hit count, so each tie has a common parity.
        tied = {group[0].bit_count() % 2 for group in groups}
        for bit in (0, 1):
            if bit not in tied and result[bit] is None:
                result[bit] = width
    return tuple(result)


def all_offsets(n, order):
    """Return the final report count and ties without a window restriction."""
    for width, reports, groups in partitions(n, order):
        if width == n or not groups:
            return reports, groups


def separating_shape(n, x, y):
    """A shortest four-hit shape distinguishing two loops tied through triples."""
    for width in range(4, n + 1):
        for a, b in combinations(range(1, width - 1), 2):
            shape = (0, a, b, width - 1)
            if count(x, n, shape) != count(y, n, shape):
                return shape
    raise RuntimeError(f"unresolved at {n} pulses")


def fourth_width(n):
    """First give the listener all triples. Return tied pairs and extra reach."""
    _, groups = all_offsets(n, 3)
    widths = [separating_shape(n, x, y)[-1] + 1
              for group in groups for x, y in combinations(group, 2)]
    return len(widths), max(widths, default=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, default=16,
                        help="last length to enumerate, with exponential cost")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--triples-first", action="store_true",
                      help="give all triples, then vary only the four-hit width")
    mode.add_argument("--parity", action="store_true",
                      help="count odd totals in one or two intervals instead")
    args = parser.parse_args()
    if args.through < 6:
        parser.error("choose at least six pulses")
    if args.parity:
        print(" n   even hits   odd hits   floor(2n/3)")
        for n in range(6, args.through + 1):
            even, odd = parity_widths(n)
            print(f"{n:2} {even:11} {odd:10} {2*n//3:13}", flush=True)
        return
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

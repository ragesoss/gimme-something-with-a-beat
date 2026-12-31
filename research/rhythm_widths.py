# SPDX-License-Identifier: GPL-3.0-only
"""Finite checks of the four-hit and even-hit switch widths in Studies 0d and 0g."""
import argparse
from collections import Counter
from itertools import combinations
from math import gcd
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rhythm


def rotation_count(n, even_hits=False):
    """Average the number of words fixed by each rotation."""
    def fixed(step):
        d = gcd(n, step)
        # The d free bits repeat n/d times. An odd repeat count requires
        # the free bits themselves to have even weight for the switch census.
        constrained = even_hits and (n // d) % 2
        return 1 << (d - constrained)

    return sum(map(fixed, range(n))) // n


def tied_pairs(n, executable=None, *, switches=False):
    """The optional native census uses the complement symmetry at weights below n/2."""
    if executable is None:
        if switches:
            for width, _, groups in rhythm.parity_partitions(n):
                if width == 2*n//3 - 2:
                    break
        else:
            _, groups = rhythm.all_offsets(n, 3)
        for group in groups:
            if switches and group[0].bit_count() % 2:
                continue
            for x, y in combinations(group, 2):
                yield x, y, 1
        return
    cmd = [str(executable.resolve()), str(n)]
    if switches:
        cmd.append("--switches")
    lines = subprocess.check_output(cmd, text=True).splitlines()
    expected = rotation_count(n, switches)
    if lines.pop() != f"total {expected}":
        raise ValueError("unexpected necklace count")
    for line in lines:
        x, y = map(int, line.split())
        yield x, y, 2 if 2*x.bit_count() < n else 1


def foldable(n, x, y):
    """Does moving one corner to its opposite always negate the count difference?"""
    half = n // 2
    mask = (1 << n) - 1
    a, b = [[((w | w << n) >> i) & mask for i in range(n)] for w in (x, y)]
    # Translate the moving corner to zero. Repetitions among the three fixed
    # corners contribute zero difference for a pair already tied through triples.
    for i, j, k in combinations(range(n), 3):
        u, v = a[i] & a[j] & a[k], b[i] & b[j] & b[k]
        if ((u & x).bit_count() + (u & a[half]).bit_count() !=
                (v & y).bit_count() + (v & b[half]).bit_count()):
            return False
    return True


def family(n, x, y):
    # The period and opposite-pair tests use pair counts, so x alone suffices.
    half = n // 2
    if (x >> half) ^ (x & ((1 << half) - 1)) == (1 << half) - 1:
        return "opposite"
    if any(n % j == 0 and rhythm.count(x, n, (0, j)) == x.bit_count()
           for j in range(1, half + 1)):
        return "repeat"
    return "fold" if foldable(n, x, y) else "other"


def census(n, executable=None):
    tally = Counter()
    for x, y, multiplicity in tied_pairs(n, executable):
        width = rhythm.separating_shape(n, x, y)[-1] + 1
        tally[family(n, x, y), width] += multiplicity
    return tally


def switch_census(n, executable=None):
    """Recheck the surviving pairs in Python and measure their actual widths."""
    if n < 6 or n % 2:
        raise ValueError("choose an even length of at least six")
    pairs, width = 0, 0
    for x, y, multiplicity in tied_pairs(n, executable if n >= 12 else None, switches=True):
        if x == y or x.bit_count() != y.bit_count() or x.bit_count() % 2:
            raise ValueError("invalid switch pair")
        first = next(w for w in range(1, n + 1) if any(
            rhythm.parity_count(x, n, shape) != rhythm.parity_count(y, n, shape)
            for shape in rhythm.intervals(w)))
        if first < 2*n//3 - 1:
            raise ValueError("pair separated before the reported tie")
        pairs += multiplicity
        width = max(width, first)
    if not pairs:
        raise ValueError("no witnesses for the lower bound")
    return pairs, width


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", default=18, type=int)
    parser.add_argument("--native", type=Path, help="compiled rhythm_ties.cpp")
    parser.add_argument("--switches", action="store_true",
                        help="test one- and two-stretch tallies on even-hit loops")
    args = parser.parse_args()
    if args.switches:
        print(" n   even-hit loops   tied one shorter   width")
        for n in range(6, args.through + 1, 2):
            pairs, width = switch_census(n, args.native)
            print(f"{n:2} {rotation_count(n, True):16} {pairs:18} {width:7}", flush=True)
        return
    print(" n   tied   opposite   repeat   fold   other   width")
    for n in range(12, args.through + 1, 2):
        counts = census(n, args.native)
        totals = [sum(v for (c, _), v in counts.items() if c == group)
                  for group in ("opposite", "repeat", "fold", "other")]
        width = max(w for _, w in counts)
        print(f"{n:2} {sum(totals):6} {totals[0]:9} {totals[1]:8} "
              f"{totals[2]:6} {totals[3]:7} {width:7}", flush=True)


if __name__ == "__main__":
    main()

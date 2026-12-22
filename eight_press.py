# SPDX-License-Identifier: GPL-3.0-only
"""Study 3n. Six more readings after two, and a conditional minimum."""

from fractions import Fraction
import json
from pathlib import Path

import choose_press as first
from contact import readings
from fixed_press import cover
from joint_press import LENGTH
import nine_press as nine
from press_bounds import COUNT_SCALE, ERROR, check, marked
from press_duration import CLIPS, report

TABLE = first.load("eight_scores.js", "eightChoices")
PILOT = tuple(TABLE["pilot"])
POOL = nine.pool(TABLE) | nine.pool(nine.TABLE) | nine.pool(first.TABLE)


def choose(early, late):
    """All eight frames in request order, starting with the two pilots."""
    return first.frames(first.branch(early, late, TABLE), TABLE)


def eight(read):
    """Call read(frame) eight times on the stored note. Return ms."""
    return first.estimate(read, TABLE)


def models(rows):
    """Read each row as a step followed by a rise, preserving decimal inputs."""
    return tuple(((t, 0, a), (s, Fraction(16001, 1000), b)) for (t, a), (s, b) in rows)


def rivals():
    """All twenty performances admit exactly the same two given replies."""
    replies, rows = first.load("eight_rivals.js", "eightRivals", Fraction)
    return replies, models(rows)


def separating():
    """Check all fits, both pilot replies and every gap on the stored note."""
    replies, pairs = rivals()
    shared = tuple(zip(PILOT, replies, strict=True))
    old = readings(2)
    return tuple(marked(pair, old, shared=shared) for pair in pairs)


def check_pool():
    """The two pilots force six more frames if chosen together from POOL."""
    if PILOT != first.PILOT or PILOT != nine.PILOT:
        raise ValueError("expected the same two pilots for all three rules")
    replies, _ = rivals()
    extra = set(choose(*replies)[2:])
    groups = separating()
    restricted = [g & POOL for g in groups]
    if len(extra) != 6 or any(extra.isdisjoint(g) for g in restricted):
        raise ValueError("the chosen plan must separate every pair")
    if len(cover(restricted)) != 6:
        raise ValueError("five follow-up frames could separate all ten pairs")
    return groups


TRIAL = (23050, 23187, 23162, 23310)
TRIAL_REPLIES = (-667, 841, -1366, -938)


def mask(frames):
    """One bit per frame, to intersect many sets without keeping large tables."""
    bits = bytearray((LENGTH+7)//8)
    for i in frames:
        bits[i//8] |= 1 << (i % 8)
    return int.from_bytes(bits, "little")


def all_pairs():
    replies, pairs = rivals()
    path = Path(__file__).with_name("eight_more.json")
    more = models(json.loads(path.read_text(encoding="utf-8"), parse_float=Fraction))
    if len(pairs) != 10 or len(more) != 165:
        raise ValueError("expected ten initial pairs and 165 further pairs")
    return replies, pairs, more


def check_all_frames():
    """Rule out every batch of three more readings, anywhere on the note."""
    replies, pairs, more = all_pairs()
    old = readings(2)
    shared = tuple(zip(PILOT, replies, strict=True))
    chosen = set(choose(*replies)[2:])

    def group(pair, extra=()):
        frames = marked(pair, old, shared=shared+extra)
        if chosen.isdisjoint(frames):
            raise ValueError("plan 5 misses a pair")
        return frames

    # Pairs 11 and 12 force two different choices. For each such choice
    # the third frame has to lie in every group it remains to hit.
    left, right = map(group, more[:2])
    if not left or not right or not left.isdisjoint(right):
        raise ValueError("expected disjoint nonempty sets")
    groups = [mask(left), mask(right)]
    groups.extend(mask(group(pair)) for pair in pairs+more[2:-1])
    trial = mask(TRIAL)
    if not all(trial & g for g in groups):
        raise ValueError("the four trial frames must separate the first 174 pairs")
    for i in left:
        missed = [g for g in groups if not ((1 << i) & g)]
        for j in right:
            possible = (1 << LENGTH)-1
            for g in missed:
                if not ((1 << j) & g):
                    possible &= g
                    if not possible:
                        break
            if possible:
                raise ValueError("three frames can hit all 174 pairs")
    # Pair 175 defeats this particular batch of four.
    last = group(more[-1], tuple(zip(TRIAL, TRIAL_REPLIES, strict=True)))
    # Holding the other three frames fixed, a one-frame move changes
    # whether the four chosen frames separate all 175 examples.
    keep = mask(TRIAL[1:])
    if 23045 in last or not all((keep | (1 << 23045)) & g for g in groups):
        raise ValueError("23045 must separate the first 174 and miss the last pair")
    if 23044 not in last or not all((keep | (1 << 23044)) & g for g in groups):
        raise ValueError("23044 must finish all 175 pairs")
    return len(left), len(right)


def crossed():
    """Count ambiguous step/rise comparisons, allowing partners to change."""
    _, pairs, more = all_pairs()
    old = readings(2)
    trials = ((23044, *TRIAL[1:]), (23122, 23176, 23231),
              (23122, 23176, 23231, 23395), (23122, 23176, 23231, 23394))
    frames = set().union(*trials)

    def readings_at(model):
        wave = check(model, old)
        return {i: wave[i] for i in frames}

    steps, rises = zip(*((readings_at(a), readings_at(b)) for a, b in pairs+more))
    counts = [0]*len(trials)
    for step in steps:
        for rise in rises:
            for j, trial in enumerate(trials):
                gap = max(abs(step[i]-rise[i]) for i in trial)
                if abs(gap-14*COUNT_SCALE) <= 2*ERROR:
                    raise ValueError("crossed gap too close to fourteen counts")
                if gap < 14*COUNT_SCALE:
                    counts[j] += 1
    return tuple(counts)


if __name__ == "__main__":
    for width in CLIPS:
        print(f"{width} ms gives {eight(lambda i: report(width, (i,))[0])} ms")
    replies, _ = rivals()
    print("Opening replies", replies, "give frames", choose(*replies)[2:])
    groups = check_pool()
    print(f"Six follow-ups required among {len(POOL)} frames")
    for j, group in enumerate(groups, 1):
        print(j, sorted(group & POOL))
    print("Single frames outside that pool separating all ten", sorted(frozenset.intersection(*groups)))
    left, right = check_all_frames()
    print(f"All {LENGTH} frames, {left} × {right} choices, none allow a third frame to finish")
    print("Four frames separating the first 174 pairs", TRIAL, "share replies on pair 175", TRIAL_REPLIES)
    print("Ambiguous comparisons out of 30625 on the four trials", crossed())
    for n, (short, long) in enumerate(first.BANDS):
        counts, total = first.check(n, TABLE)
        print(f"Through {short} ms, {sum(counts)} rectangles across {len(counts)} plans. "
              f"From {long} ms, {total} rectangles.")

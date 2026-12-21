# SPDX-License-Identifier: GPL-3.0-only
"""Blind calibration from the motionless bridge. See studies/02b-room.md.

Run with Python 3.10+. Only the generated WAV beside this file is read.
The decoder gets four known frequencies, the starts, PCM values, and the
stationary-bridge constraint. The room and kicks are used only to generate
the fixture and to compare the answer in tests.
"""

import cmath
from itertools import permutations
from math import pi, prod, sqrt
from pathlib import Path
import struct
import wave

import bridge

RATE = 24_000
SECONDS = 3
GAP = RATE // 5
START = RATE // 20
HOP = 6010
FREQUENCIES = bridge.pitches(bridge.A)
ROOTS = bridge.modes(bridge.A)

# Synthetic complex gains at the four positive frequencies, in pitch order.
PATH = (0.8+0.6j, -0.5+0.5j, 0.6-0.8j, 0.4+0.3j)
MOVED = (*PATH[:3], -PATH[3])
HITS = ((1, 1, 1), (1, 2, 1), (1, 1, 2), (2, 1, 1))


def sensed(hit, response=PATH, model=bridge.A):
    return tuple(c*a for c, a in zip(bridge.coefficients(model, hit), response))


def other_path(response=PATH):
    """The alternative fixed path that conceals every (1,w,1) strike."""
    return tuple(a*(x*x-3)/(sqrt(3)*(x*x-1)) for a, x in zip(response, ROOTS))


def listening_lines():
    """Four strikes with one path, then the fourth again with a changed path."""
    for hit, response in zip((*HITS, HITS[-1]), (PATH, PATH, PATH, PATH, MOVED)):
        yield [(f, abs(z), cmath.phase(z)) for f, z in zip(FREQUENCIES, sensed(hit, response))]


def analysis_rows(hop=HOP):
    """Invert eight real samples by Lagrange interpolation at eight nodes.

    A common offset of the first sample is absorbed into the unknown path.
    The two complex exponentials for one real sinusoid each carry half
    its amplitude. Return weights that extract the positive one, times two.
    """
    positive = tuple(cmath.exp(2j*pi*f*hop/RATE) for f in FREQUENCIES)
    nodes = positive + tuple(z.conjugate() for z in positive)
    if len(set(nodes)) != len(nodes):
        raise ValueError("repeated folded frequency")
    rows = []
    for j in positive:
        poly = [2.0]
        for z in nodes:
            if z != j:
                poly = [(b-z*a)/(j-z) for a, b in zip(poly+[0], [0]+poly)]
        rows.append(poly)
    return rows


def extract(samples, hop=HOP, half_width=0.5):
    """Complex coefficient centres and error radii for bounded sample errors."""
    if len(samples) != 8:
        raise ValueError("need eight readings for four modes")
    rows = analysis_rows(hop)
    return (tuple(sum(a*y for a, y in zip(row, samples)) for row in rows),
            tuple(half_width*sum(map(abs, row)) for row in rows))


def wav_rows(hop=HOP, offset=0):
    """Read eight signed integers per strike, excluding both 8 ms fades."""
    start = START + offset
    if hop <= 0 or start < RATE//125 or start + 7*hop >= RATE*SECONDS - RATE//125:
        raise ValueError("samples must be inside the unfaded region")
    with wave.open(str(Path(__file__).parent/"audio"/"02-room.wav"), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, RATE):
            raise ValueError("expected mono 16-bit samples at 24 kHz")
        for i in range(5):
            counts = []
            for k in range(8):
                f.setpos(i*(SECONDS*RATE+GAP) + start + k*hop)
                counts.append(struct.unpack("<h", f.readframes(1))[0])
            yield extract(counts, hop)


def multiply(a, b):
    """Enclose the product of two complex discs, ignoring floating roundoff."""
    x, dx = a
    y, dy = b
    return x*y, abs(x)*dy + abs(y)*dx + dx*dy


def possible_offsets(row, ref, radius=1200):
    """Keep integer delays whose de-rotated products can be real in every mode.

    Positive offset means that a row was read later relative to its strike.
    A matching delay is a necessary condition, not a proof of a shared path.
    """
    products = [multiply(a, (z.conjugate(), r))
                for a, (z, r) in zip(zip(*row), zip(*ref))]
    return [k for k in range(-radius, radius+1)
            if all(abs((v*cmath.exp(-2j*pi*f*k/RATE)).imag) <= e
                   for (v, e), f in zip(products, FREQUENCIES))]


def align(row, offset):
    return (tuple(z*cmath.exp(-2j*pi*f*offset/RATE)
                  for z, f in zip(row[0], FREQUENCIES)), row[1])


def increment(before, after, separation, hop=HOP):
    """Predict the old modal amplitudes at the start of 'after' and subtract.

    Separation is the number of samples from the first pre-strike reading
    to the first post-strike reading. Includes both blocks' rounding costs.
    """
    old, r = align(extract(before, hop), -separation)
    new, s = extract(after, hop)
    return tuple(a-b for a, b in zip(new, old)), tuple(x+y for x, y in zip(r, s))


def ringing_rows():
    """Three synthetic pairs of eight readings, rounded like 16-bit PCM.

    The previous impulse was three seconds earlier. Use the same sampler
    throughout. The onset of the new kick defines time zero.
    """
    def block(weights, start):
        return [round(10000*sum((z*cmath.exp(2j*pi*f*(start+k*HOP)/RATE)).real
                                for z, f in zip(weights, FREQUENCIES)))
                for k in range(8)]

    for hit, previous in zip(HITS[:3], reversed(HITS[1:])):
        old = [0.5*z*cmath.exp(2j*pi*f*3) for z, f in zip(sensed(previous), FREQUENCIES)]
        new = [a+b for a, b in zip(old, sensed(hit))]
        before = block(old, START-8*HOP)
        after = block(new, START)
        yield before, after, block(old, START)


def cofactors(readings):
    """Four signed 3-by-3 minors, each as a centre and an error radius."""
    if len(readings) != 3:
        raise ValueError("select three strikes")
    result = []
    for omit in range(4):
        value = radius = 0
        for p in permutations(j for j in range(4) if j != omit):
            inversions = sum(x > y for i, x in enumerate(p) for y in p[i+1:])
            term = ((-1)**(inversions+omit), 0)
            for (row, errors), j in zip(readings, p):
                term = multiply(term, (row[j], errors[j]))
            value += term[0]
            radius += term[1]
        result.append((value, radius))
    return result


def correct(row, calibration):
    """Signed return up to an unknown scale, including uncertainty."""
    return [multiply(y, w) for y, w in zip(zip(*row), calibration)]


def tau_band(row, calibration):
    """Outer interval for the real tau. None means the bound is inconclusive."""
    cs = correct(row, calibration)
    other = [prod(x for x in ROOTS if x != j) for j in ROOTS]
    denominator = sum(x*c for x, (c, _) in zip(ROOTS, cs))
    lower = abs(denominator) - sum(abs(x)*r for x, (_, r) in zip(ROOTS, cs))
    if lower <= 0:
        return None
    centre = sum(x*c for x, (c, _) in zip(other, cs))/denominator
    radius = sum(abs(a-centre*b)*r
                 for a, b, (_, r) in zip(other, ROOTS, cs))/lower
    return centre.real-radius, centre.real+radius


def residual(row, calibration):
    """Test the withheld row's zero sum against the first three strikes."""
    cs = correct(row, calibration)
    return abs(sum(c for c, r in cs)), sum(r for c, r in cs)


def main():
    for hop in (HOP, 4007):
        rows = list(wav_rows(hop))
        weights = cofactors(rows[:3])
        print("Sample spacing", hop, "frames")
        print("  Minors clear of zero", sum(abs(v) > e for v, e in weights), "of 4")
        for i, row in enumerate(rows[:3], 1):
            answer = tau_band(row, weights)
            print("  Strike", i, "tau", answer or "unresolved")
        for i, row in enumerate(rows[3:], 4):
            value, radius = residual(row, weights)
            print(f"  Strike {i}   residual / error radius {value/radius:.5g}",
                  "incompatible" if value > radius else "no rejection")

    rows = list(wav_rows())
    weights = cofactors(rows[:3])
    late = list(wav_rows(offset=480))[3]
    candidates = possible_offsets(late, rows[0])
    print("Late fourth strike, possible sample offsets", candidates)
    if len(candidates) == 1:
        for label, row in (("unaligned", late), ("aligned", align(late, candidates[0]))):
            value, radius = residual(row, weights)
            print(f"  {label}   residual / error radius {value/radius:.5g}")

    changes = [increment(before, after, 8*HOP)
               for before, after, _ in ringing_rows()]
    corrected = cofactors(changes)
    print("Old note ringing, tau from changes")
    for row in changes:
        print("   ", tau_band(row, corrected))


if __name__ == "__main__":
    main()

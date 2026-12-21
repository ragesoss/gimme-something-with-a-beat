# SPDX-License-Identifier: GPL-3.0-only
"""Three strings on a moving bridge. See studies/02a-three-strings.md.

Only the symmetric, lossless model. The scalar sensor records bridge velocity
after an instantaneous velocity kick to the three strings. The only audio
read is the synthetic pair included with this study.
"""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import struct
import wave
from math import cos, fsum, pi, prod, sqrt

# Each instrument is (D = squared half-spread in matrix units, G = coupling²).
A = (9, 1)
B = (3, 3)
C = (6, 1)
D = (3, 2)
LIMIT = (1 + sqrt(13))/2


def modes(instrument):
    spread2, coupling2 = instrument
    mid = (spread2 + 3*coupling2)/2
    r = sqrt(mid*mid - spread2*coupling2)
    outer, inner = sqrt(mid+r), sqrt(mid-r)
    return -outer, -inner, inner, outer


def pitches(instrument, centre=440):
    return tuple(sqrt(centre**2 + centre*x/2) for x in modes(instrument))


def coefficients(instrument, strike):
    """Signed weights of four cosines, with the physical scale left intact."""
    spread2, coupling2 = instrument
    left, middle, right = strike
    xs = modes(instrument)
    linear = sqrt(spread2)*(right-left)
    return tuple(
        -sqrt(coupling2)*(sum(strike)*x*x + linear*x - spread2*middle)
        / prod(x-other for other in xs if other != x)
        for x in xs
    )


def ratios(xs, weights):
    """Recover the monic transfer numerator x² + linear*x - tau.

    Add the four fractions over their common denominator, then remove the
    unknown overall gain. Valid for a nonzero strike in the stated model.
    """
    total = fsum(xs)
    leading = fsum(x*c for x, c in zip(xs, weights))
    linear = fsum(x*(x-total)*c for x, c in zip(xs, weights))/leading
    tau = fsum(c*prod(y for y in xs if y != x) for x, c in zip(xs, weights))/leading
    return linear, tau


def samples(instrument, strike, hop=6010, rate=24000, centre=440):
    """Four samples before any edge fades or quantisation."""
    fs = pitches(instrument, centre)
    cs = coefficients(instrument, strike)
    return tuple(fsum(c*cos(2*pi*f*k*hop/rate) for c, f in zip(cs, fs))
                 for k in range(4))


def read_four(frequencies, values, hop=6010, rate=24000):
    """Invert the cosine matrix using Lagrange polynomials at the folded nodes.

    This is an exact-data demonstration with known frequencies. A near
    coincidence of nodes can make it numerically useless.
    """
    nodes = [cos(2*pi*f*hop/rate) for f in frequencies]
    if len(nodes) != 4 or len(set(nodes)) != 4:
        raise ValueError("need four distinct cosine nodes")
    y0, y1, y2, y3 = values
    m2 = (y2+y0)/2
    m3 = (y3+3*y1)/4
    result = []
    for z in nodes:
        a, b, c = (t for t in nodes if t != z)
        result.append((m3 - (a+b+c)*m2 + (a*b+b*c+c*a)*y1 - a*b*c*y0)
                      / ((z-a)*(z-b)*(z-c)))
    return tuple(result)


def wav_triples(hop):
    """Read the included synthetic clip, with its known start times and rate."""
    with wave.open(str(Path(__file__).parent/"audio"/"02-three-strings.wav"), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, 24000):
            raise ValueError("expected mono 16-bit samples at 24 kHz")
        for start in (0, 124800):
            y = []
            for k in (1, 2, 3):
                f.setpos(start+k*hop)
                y.append(struct.unpack("<h", f.readframes(1))[0])
            yield tuple(y)


def quantisation_interval(triple, hop):
    """Outer bounds on tau, conditional on the exact common frequencies.

    y[0] = 0 by construction. Bound the unrounded y[1:4] by half a count.
    Return None if the scale can vanish. No physical constraints on the box.
    """
    xs = modes(A)
    freqs = pitches(A)
    corners = []
    for delta in product((-0.5, 0.5), repeat=3):
        values = (0, *(y+d for y, d in zip(triple, delta)))
        weights = read_four(freqs, values, hop)
        scale = fsum(x*c for x, c in zip(xs, weights))
        corners.append((scale, weights))
    if min(s for s, _ in corners) <= 0 <= max(s for s, _ in corners):
        return None
    taus = [ratios(xs, w)[1] for _, w in corners]
    return min(taus), max(taus)


def candidate_shares(instrument, tau):
    """Exact middle shares, allowing the two assignments to D and 3G."""
    spread2, coupling2 = instrument
    return {Q(tau, d) for d in (spread2, 3*coupling2) if 0 < tau < d}


def comparison():
    """Frequencies and absolute-sum-normalised lines for the listening A/B."""
    for instrument in (A, B):
        cs = coefficients(instrument, (1, 1, 1))
        yield [(f, c/sum(map(abs, cs)), 0) for f, c in zip(pitches(instrument), cs)]


def main():
    print("The shared frequencies in Hz", *(f"{f:.6f}" for f in pitches(A)))
    for instrument in (A, B):
        cs = coefficients(instrument, (1, 1, 1))
        print("D, G", instrument, "outer / inner", round(abs(cs[0]/cs[1]), 7))
        observed = samples(instrument, (1, 1, 1))
        fit = read_four(pitches(A), observed)
        print("    recovered linear and tau",
              *(round(x, 9) for x in ratios(modes(A), fit)))
    for hop in (6000, 6010):
        for triple in wav_triples(hop):
            interval = quantisation_interval(triple, hop)
            print("    hop", hop, "PCM", triple, "tau", interval or "scale may vanish")
    print("First ambiguous maximum/minimum kick ratio", LIMIT)
    for instrument, strike in ((A, (LIMIT, 1, LIMIT)), (B, (1, LIMIT, 1))):
        print("    monic numerator data", ratios(modes(instrument),
                                                 coefficients(instrument, strike)))
    first = candidate_shares(A, Q(9, 5))
    second = candidate_shares(C, Q(6, 5))
    print("First band", *sorted(first))
    print("Second band", *sorted(second))
    print("Shared", *(first & second))


if __name__ == "__main__":
    main()

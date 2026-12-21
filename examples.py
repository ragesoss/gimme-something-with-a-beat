# SPDX-License-Identifier: GPL-3.0-only
"""Reproduce the six examples with Python 3.10+ and the standard library."""

from fractions import Fraction as Q
from itertools import product
from math import inf, log2, pi, sin, sqrt


def offsets(h):
    """Deviations of squared, normalised partial frequencies in tuning A."""
    w = Q(h*h - 1, 8)
    return -12 + 2*w, -3 + 3*w, 15 - 5*w


def partials(h, sign=1):
    return sorted(440*h*sqrt(1 + (4*(h*h - 1) + sign*d)/10000)
                  for d in offsets(h))


def recover_first(orders, rows):
    """Evaluate the monic polynomial at x=1 by Lagrange interpolation.

    The input rows contain the three exact transformed deviations, in any
    order. Return the three non-leading coefficients, descending powers of z.
    """
    if len(set(orders)) != 4 or len(orders) != 4 or len(rows) != 4:
        raise ValueError("need four distinct complete orders")
    result = [Q(0)] * 3
    for h, (a, b, c) in zip(orders, rows):
        weight = Q(1)
        for j in orders:
            if h != j:
                weight *= Q(1-j*j, h*h-j*j)
        for i, term in enumerate((-a-b-c, a*b+a*c+b*c, -a*b*c)):
            result[i] += weight*term
    return tuple(result)


# In units of 176 Hz², after removal of 193601 times the identity.
PAIRS = ((-5, -5, 5), (-7, 1, 3))


def modes(u, v, g):
    """Two eigenvalues and the share of the low mode in the symmetric return."""
    mid = Q(u+v, 2) + g
    gap = sqrt(float(Q(u-v, 2)**2 + g*g))
    low, high = mid-gap, mid+gap
    return low, high, (high - Q(u+v, 2))/(high-low)


def coherent_mean(delta, length, rate):
    """Magnitude of a sampled tone's mean. Length is a sample count."""
    r = delta / rate
    if r == round(r):
        return 1.0
    r -= round(r)
    return abs(sin(pi*length*r)/(length*sin(pi*r)))


def remaining(delta, length, rate):
    return 1 - coherent_mean(delta, length, rate)**2


def bounds(edges, start, end):
    """Tight interval for end minus start for feasible, closed edge bounds."""
    points = {start, end} | {v for a, b, _, _ in edges for v in (a, b)}
    dist = {(a, b): 0 if a == b else inf for a in points for b in points}
    for a, b, lo, hi in edges:
        dist[a, b] = min(dist[a, b], hi)
        dist[b, a] = min(dist[b, a], -lo)
    for k, i, j in product(points, repeat=3):
        dist[i, j] = min(dist[i, j], dist[i, k] + dist[k, j])
    if any(dist[i, i] < 0 for i in points):
        raise ValueError("inconsistent cycle")
    return -dist[end, start], dist[start, end]


def interval_tracks(rho=Q(0)):
    return [(a, b, Q(4, 5)-rho, Q(6, 5)+rho)
            for a, b in (("D2", "D3"), ("D3", "A4"))]


def album(ab=True, bc=True, anchor=True):
    """Every assignment and source compatible with the selected clips."""
    for a, b, c in product((-1, 1), repeat=3):
        if (ab and a == b) or (bc and b == c) or (anchor and a != -1):
            continue
        for source, pitch in (("B", b), ("C", c)):
            if pitch == 1:
                yield (a, b, c), source


# The target contains a high line. Which key supplied it?
WORLDS = tuple(product(("B", "C"), range(4)))
PROBES = {
    "bass": lambda source, bass: bass,
    "C alone": lambda source, bass: source,
    "both": lambda source, bass: (879, 881),
}


def design(probe):
    """Uniform prior. Return number of outcomes, bits, worst remaining labels."""
    cells = {}
    for world in WORLDS:
        cells.setdefault(probe(*world), []).append(world)
    bits = sum(len(c)*log2(len(WORLDS)/len(c)) for c in cells.values())/len(WORLDS)
    worst = max(len({w[0] for w in c}) for c in cells.values())
    return len(cells), bits, worst


def main():
    print("1   Deviations by partial order")
    for h in (1, 3, 5, 7, 2):
        print(f"    {h}   " + "  ".join(
            ", ".join(map(str, sorted(s*x for x in offsets(h)))) for s in (1, -1)))
    for sign in (1, -1):
        orders = [3, 5, 7, 2]
        rows = [sorted(sign*x for x in offsets(h)) for h in orders]
        print("    Recovered coefficients", *recover_first(orders, rows))
    print("2   Low, high, symmetric low share")
    for row in PAIRS:
        print("   ", *modes(*row))
    print("3   Residual energy at 0.25 Hz mismatch")
    for n in (48000, 4800):
        print(f"    {n} samples   {remaining(0.25, n, 24000):.6%}")
    print("4   Bounds after allowing for drift")
    for rho in (Q(0), Q(7, 10)):
        print("   ", rho, "   ", *bounds(interval_tracks(rho), "D2", "A4"))
    print("5   (A,B,C), key responsible for 881 Hz")
    for ab, bc in product((False, True), repeat=2):
        print(f"    AB={ab}  BC={bc}   {list(album(ab, bc))}")
    print("6   Outcomes, bits, worst number of remaining source labels")
    for name, probe in PROBES.items():
        print("   ", name, *design(probe))


if __name__ == "__main__":
    main()

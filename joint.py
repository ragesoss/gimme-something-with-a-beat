# SPDX-License-Identifier: GPL-3.0-only
"""Retain the joint calibration from Study 5a instead of four projections.

Units in this file are Hz, relative to A4. The four target counts are
fixed in the theorem. All inequalities use rational arithmetic.
"""

from fractions import Fraction as Q
from itertools import product

from transfer import (HOP, HZ, RATE, TOL, Unresolved, calibrate, drift_bounds, pair_interval,
                      sine, takes, target)


def vertices(poly):
    """All feasible quartics form the convex hull of these 16 points."""
    base = poly.coefficients
    width = poly.entry_error
    if any(c+width*poly.radius*sum(abs(v[j]) for v in poly.columns) >= 0
           for j, c in enumerate(base)):
        raise Unresolved("this parametrisation requires negative coefficients")
    for signs in product((-1, 1), repeat=4):
        delta = tuple(width*sum(a*b for a, b in zip(signs, row))
                      for row in zip(*poly.columns))
        scale = (1-sum(base))/(1+sum(delta))
        yield tuple(a+scale*b for a, b in zip(base, delta))


def evaluate(c, hz):
    """Value at signed detuning hz, with error at most 16 * radius * TOL."""
    x = -sine(hz*HZ, HOP)
    a, b, d, e = c
    return a+b*x+d*(2*x*x-1)+e*x*(4*x*x-3)+8*x**4-8*x*x+1


def flat_sum(poly, bands):
    """Upper bound on the sum of the two flat detunings in absolute Hz.

    Use the same convex weights on the vertices for both displacements.
    Bounding each root independently loses the crucial constraint.
    """
    corners = list(vertices(poly))
    err = 16*poly.radius*TOL
    # Twice differentiating the cosine expansion costs at most (4 λ)^2.
    curvature = 16*poly.radius*(2*Q(22, 7)*HOP/RATE)**2
    sums = [0]*len(corners)
    for a, b in bands[:2]:
        left, right = Q(a, HZ), Q(b, HZ)
        if not left < right < 0:
            raise Unresolved("expected a negative frequency offset")
        mid = (left+right)/2
        width = right-left
        slopes = [(evaluate(c, right)-evaluate(c, left))/width for c in corners]
        slack = 2*err/width + curvature*width/2
        lo, hi = min(slopes)-slack, max(slopes)+slack
        if lo <= 0 <= hi:
            raise Unresolved("slope can vanish")
        for i, c in enumerate(corners):
            # The true negative root t satisfies -t = -mid + P(mid)/P'(ξ).
            v = evaluate(c, mid)
            sums[i] += -mid + max((v+e)/d for e in (-err, err) for d in (lo, hi))
    return max(sums), tuple(sums)


def enclose_root(poly, vertex, band):
    """Enclose a feasible single root to within 0.0000001 Hz."""
    lo, hi = (Q(x, HZ) for x in band)
    err = 16*poly.radius*TOL
    start = evaluate(vertex, lo)
    stop = evaluate(vertex, hi)
    if min(abs(start), abs(stop)) <= err or start*stop >= 0:
        raise Unresolved("need a sign change at this vertex")
    while hi-lo > Q(1, 10**7):
        mid = (lo+hi)/2
        value = evaluate(vertex, mid)
        if abs(value) <= err:
            raise Unresolved("ambiguous sign at midpoint")
        if value*start > 0:
            lo = mid
        else:
            hi = mid
    return lo, hi


def pair_ceiling(total):
    """Cover every mixed pair with |outer|+|inner| <= total, in Hz.

    Valid for inner in [0.15, 0.30] and outer in [0.75, 1]. Split only
    cells whose current upper bound has not yet ruled out 24 counts.
    """
    cells = [(Q(15, 100), Q(30, 100))]
    upper = count = 0
    while cells:
        a, b = cells.pop()
        bound = pair_interval((a*HZ, b*HZ), (7500, (total-a)*HZ))[1]
        if bound >= 24:
            if b-a < Q(1, 10**8):
                raise Unresolved("this total may allow the two modes to fit")
            mid = (a+b)/2
            cells.extend(((a, mid), (mid, b)))
        else:
            upper = max(upper, bound)
            count += 1
    return upper, count


def check_threshold(poly):
    """Verify both sides of the threshold and the loss on taking projections."""
    bands = poly.brackets()
    if not all(a < b < 0 for a, b in bands[:2]) or bands[2][0] <= 0:
        raise Unresolved("expected two modes on each side of 440")
    # Check the same-band estimates and the domain of pair_ceiling up to
    # 0.067 Hz. This covers both ends of our bracket.
    inside, outside, _ = drift_bounds(bands, 670)
    if max(inside, outside) >= 24:
        raise Unresolved("a pair in the same band may suffice")
    for k, (a, b) in enumerate(bands):
        low, high = (1500, 3000) if k in (1, 2) else (7500, HZ)
        if not (low+670 <= min(abs(a), abs(b)) and max(abs(a), abs(b)) <= high-670):
            raise Unresolved("detunings outside the mixed-pair domain")

    joint, _ = flat_sum(poly, bands)
    other = max(Q(max(map(abs, bands[i]))+max(map(abs, bands[j])), HZ)
                for i, j in ((0, 2), (3, 1), (3, 2)))
    calibration = max(other, joint)
    total = Q("1.128625")
    if calibration + Q("0.06666") > total:
        raise Unresolved("the total may reach the target")
    upper, cells = pair_ceiling(total)

    # One actual calibration vertex, then two different vertices for the
    # reader restricted to marginal information. All costs round upwards.
    corners = list(vertices(poly))
    p, s = Q("0.235"), Q("0.89363")
    capacity, _ = pair_interval((p*HZ, p*HZ), (s*HZ, s*HZ))
    if capacity <= 24:
        raise Unresolved("the proposed pair fails the target test")

    def cost(i, j):
        left, right = enclose_root(poly, corners[i], bands[j])
        new = -s if j == 0 else -p
        return max(abs(left-new), abs(right-new))

    feasible = cost(7, 0)+cost(7, 1)
    separate = cost(4, 0)+cost(7, 1)
    if feasible > Q("0.06667") or separate > Q("0.06666"):
        raise Unresolved("a rival is outside its drift allowance")
    return calibration, upper, cells, capacity, feasible, separate


def main():
    if target(1) != (-12, -12, 12, 12):
        raise Unresolved("this proof is for the four target readings of Study 5a")
    poly = calibrate(takes())
    calibration, upper, cells, capacity, feasible, separate = check_threshold(poly)
    print("Upper bound on any mixed sum in Hz", float(calibration))
    print(cells, "cells at total 1.128625 Hz. Upper bound in counts", float(upper))
    print("Old-only capacity at 0.235 and 0.89363 Hz, at least", float(capacity))
    print("Motion for one feasible calibration in Hz, at most", float(feasible))
    print("Motion after combining projections in Hz, at most", float(separate))
    print("At 0.06666 Hz the joint fit requires a new tone. Marginals allow ringing.")
    print("At 0.06667 Hz the joint fit also allows ringing.")


if __name__ == "__main__":
    main()

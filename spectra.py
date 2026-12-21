# SPDX-License-Identifier: GPL-3.0-only
"""Before and after a local loss. Exact arithmetic for the example in 2d.

Polynomials are in descending powers. The worked example has integer held
stiffnesses. The proof for arbitrary real parameters uses conjugate roots.
"""

from fractions import Fraction as Q
from math import isqrt

BEFORE = (1, 10, 78, 364, 1398, 3644, 7867, 10256, 10812)
AFTER = (1, 12, 94, 466, 1746, 4630, 9387, 12288, 10812)


def divide(top, bottom):
    """Monic long division. Return the quotient and the NEGATIVE remainder."""
    rest = list(top)
    quotient = []
    for i in range(len(top)-len(bottom)+1):
        c = rest[i]
        quotient.append(c)
        for j, value in enumerate(bottom):
            rest[i+j] -= c*value
    return tuple(quotient), tuple(-x for x in rest[len(quotient):])


def partners(u):
    """Factor U for two distinct positive integer partner stiffnesses."""
    total, middle, linear, product = u[1:]
    if product <= 0 or product.denominator != 1:
        raise ValueError("need integer partner stiffnesses for this example")
    for k in range(1, isqrt(int(product))+1):
        h = product/k
        if h.denominator != 1 or h == k:
            continue
        a = (linear-k*total)/(h-k)
        b = total-a
        if (a*b+k+h == middle and min(a, b) >= 0
                and a*a < 4*k and b*b < 4*h):
            return (a, k), (b, h)
    raise ValueError("no distinct underdamped integer-stiffness pair")


def recover(before, after):
    """The added loss, bridge (loss, stiffness), then three strings.

    Each string has (natural loss, held stiffness, coupling squared).
    The touched string comes first. Assumes one extra loss on a string.
    """
    if len(before) != 9 or len(after) != 9 or before[0] != 1 or after[0] != 1:
        raise ValueError("need two complete monic polynomials")
    change = tuple(Q(x)-Q(y) for x, y in zip(after, before))
    gamma = change[1]
    if gamma <= 0 or change[-1] != 0 or before[-1] <= 0:
        raise ValueError("expected added loss with fixed positive stiffness")
    minor = tuple(x/gamma for x in change[1:-1])
    (_, ad, kd), rem = divide(before, minor)
    zero, *rem = rem
    if zero or rem[0] <= 0 or ad < 0 or kd <= 0:
        raise ValueError("invalid touched string")
    u = tuple(x/rem[0] for x in rem)
    (_, ab, kb), v = divide(minor, u)
    zero, *v = v
    if zero:
        raise ValueError("unexpected cubic in the second remainder")
    (a, k), (b, h) = partners(u)
    # v = c1^2 D2 + c2^2 D1, with D1 = s^2 + a*s + k.
    c1 = (v[2]-k*v[0])/(h-k)
    c2 = v[0]-c1
    if min(c1, c2) <= 0 or c1*b+c2*a != v[1] or ab < 0 or kb <= 0:
        raise ValueError("inconsistent couplings or bridge")
    return gamma, (ab, kb), ((ad, kd, rem[0]), (a, k, c1), (b, h, c2))


if __name__ == "__main__":
    extra, bridge, strings = recover(BEFORE, AFTER)
    print("Added loss", extra, "bridge loss and stiffness", *bridge)
    for name, string in zip(("Touched", "Partner", "Partner"), strings):
        print(name, "loss, held stiffness, squared coupling", *string)

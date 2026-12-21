# SPDX-License-Identifier: GPL-3.0-only
"""Which frames distinguish a step from a rise? See studies/03d-phase.md.

The fits use only the 49 signed counts in Study 3c. Design comparisons use
real predictions before rounding. New readings have separate pointwise
error bounds. Nothing here needs the values at the proposed frames.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import atan2, cos, hypot, pi, sin, sqrt, tau

from contact import (COUNT, FIRST, MODES, NOMINAL, RATE, RMS, STRIDE,
                     ramp_exponent, readings)
from dominance import combine, dot, duals, norm

OLD = tuple(FIRST+k*STRIDE for k in range(COUNT))
CENTRE = 975*RATE//1000
HALF = RATE//100
NEW = tuple(i for i in range(CENTRE-HALF, CENTRE+HALF+1) if i not in OLD)
LEVELS = (8000, 2800, 6000, 2100)
PHASES = (0, 0.3, 1.3, -0.2)
TARGET, EARLY, PARTNER = 23395, 231, 23177
PAIR = {TARGET: 1, PARTNER: -1}
TENTH = pi/1800
SIGNS = (-1, -1, 1, -1)

# A contrast and two rival histories found numerically. Check both sides
# directly: neither the search algorithm nor its stopping test is needed.
FIVE = {23176: -55368, 23177: -349537, 23381: -65, 23395: 501414, 23613: -93615}
RIVALS = (
    (7984.8982752, -5.8300525, 2675.8509832, -824.5409527,
     1550.4341045, -5596.2688692, 2084.3564992, 334.9191895),
    (7969.7940784, 17.0241797, 2684.7883020, -836.2090022,
     1538.2642322, -5589.7517524, 2098.1486994, 307.2974833),
)


@lru_cache(maxsize=1200)
def row(frame, gradual):
    """Cosine and sine response to each initial quadrature pair."""
    if not 192 <= frame < 3*RATE//2-192:
        raise ValueError("choose a frame outside the playback fades")
    u = (frame-CENTRE)/STRIDE
    half = HALF/STRIDE
    loss = ramp_exponent(u+half, 2*half) if gradual else max(0, u)
    gain = float(NOMINAL)**float(loss)
    values = []
    for h, string, r in MODES:
        scale = float(r)**(frame/STRIDE)*(gain if string == "A" else 1)
        # 440/24000 = 11/600. Reduce angles before evaluating the carriers.
        angle = tau*(11*h*frame % 600)/600
        values.extend((scale*cos(angle), scale*sin(angle)))
    return tuple(values)


def columns(gradual):
    return tuple(zip(*(row(i, gradual) for i in OLD)))


def response(weights, gradual):
    return combine([row(i, gradual) for i in weights], weights.values())


def coefficients(phases):
    return tuple(x for a, p in zip(LEVELS, phases) for x in (a*cos(p), -a*sin(p)))


def residual(cols, coeff, y):
    return norm([a-b for a, b in zip(combine(cols, coeff), y)])


def max_cosine(theta, radius):
    distance = abs((theta+pi) % tau-pi)
    return cos(max(0., distance-radius))


def phase_range(weights, gradual, radius):
    """Sharp extrema on independent arcs with known levels, before old-data cuts."""
    if radius < 0:
        raise ValueError("negative phase radius")
    v = response(weights, gradual)
    low = high = 0.
    for a, p, x, y in zip(LEVELS, PHASES, v[::2], v[1::2]):
        angle = p+atan2(y, x)
        scale = a*hypot(x, y)
        low -= scale*max_cosine(angle+pi, radius)
        high += scale*max_cosine(angle, radius)
    return low, high


def arc_gap(weights, radius):
    """Step minimum minus rise maximum per unit absolute weight."""
    return (phase_range(weights, False, radius)[0]
            -phase_range(weights, True, radius)[1])/sum(map(abs, weights.values()))


def opposed_phases(shifts):
    """The step follows shifts, the ramp follows their negatives."""
    return tuple(coefficients(tuple(p+sign*d for p, d in zip(PHASES, shifts)))
                 for sign in (1, -1))


def compare(rivals, y):
    """Original RMS errors and largest absolute difference on unused frames."""
    rms = tuple(residual(columns(r), a, y)/sqrt(COUNT) for r, a in enumerate(rivals))
    gaps = {i: abs(dot(row(i, False), rivals[0])-dot(row(i, True), rivals[1]))
            for i in NEW}
    i = max(gaps, key=gaps.get)
    return rms, gaps[i], i


@dataclass(frozen=True)
class Fit:
    gradual: bool
    centre: tuple
    inverse: tuple
    radius: float

    def interval(self, weights):
        v = response(weights, self.gradual)
        m = dot(v, self.centre)
        width = self.radius*norm(combine(self.inverse, v))
        return m-width, m+width


def fit(gradual, y, rms=RMS):
    """All levels and phases are free. Require a full-rank, feasible fit."""
    if len(y) != COUNT or rms < 0:
        raise ValueError("need 49 counts and a nonnegative RMS allowance")
    cols = columns(gradual)
    inverse = duals(cols)
    centre = tuple(dot(w, y) for w in inverse)
    unused = COUNT*rms**2-residual(cols, centre, y)**2
    if unused < 0:
        raise ValueError("hypothesis excluded by the original readings")
    return Fit(gradual, centre, inverse, sqrt(unused))


def margin(fits, weights):
    """Signed gap per unit absolute weight, positive when step is higher."""
    return (fits[0].interval(weights)[0]-fits[1].interval(weights)[1])/sum(
        map(abs, weights.values()))


def phase_paths(gradual, y):
    """For each new frame choose one path through phase space, levels fixed.

    Use the tangent only to pick a direction. Evaluate the actual endpoints,
    and bound the residual along the entire path with a Taylor remainder.
    """
    cols = columns(gradual)
    nominal = coefficients(PHASES)
    base = residual(cols, nominal, y)
    tangents = [(-a*sin(p), -a*cos(p)) for a, p in zip(LEVELS, PHASES)]
    jacobian = [combine(cols[2*j:2*j+2], t) for j, t in enumerate(tangents)]
    inv = duals(jacobian)
    envelopes = [tuple(a*hypot(x, z) for x, z in zip(c, s))
                 for a, c, s in zip(LEVELS, cols[::2], cols[1::2])]
    for i in NEW:
        v = row(i, gradual)
        gradient = [dot(v[2*j:2*j+2], t) for j, t in enumerate(tangents)]
        direction = combine(inv, gradient)
        scale = 160/norm(direction)
        delta = tuple(scale*dot(w, direction) for w in inv)
        linear = norm(combine(jacobian, delta))
        remainder = norm(combine(envelopes, [d*d/2 for d in delta]))
        ends = [dot(v, coefficients([p+sign*d for p, d in zip(PHASES, delta)]))
                for sign in (-1, 1)]
        yield i, (base+linear+remainder)/sqrt(COUNT), min(ends), max(ends)


def single_check(y):
    """Smallest overlap and largest path RMS bound across the whole grid."""
    overlap, worst = float("inf"), 0.
    for s, r in zip(phase_paths(False, y), phase_paths(True, y)):
        assert s[0] == r[0]
        overlap = min(overlap, min(s[3], r[3])-max(s[2], r[2]))
        worst = max(worst, s[1], r[1])
    return overlap, worst


def main():
    y = readings(2)
    print(len(NEW), "unused frames, allowing", RMS, "counts RMS on the old readings")
    for degrees in (0, 0.099, 0.1):
        radius = degrees*pi/180
        print(f"±{degrees} degrees, gap at {TARGET}: {arc_gap({TARGET: 1}, radius):.6f}")
    small = opposed_phases([s*TENTH for s in SIGNS])
    print("Opposite corners, original RMS, largest gap and frame:", compare(small, y))
    print("Early and late, normalised gap:", arc_gap({TARGET: 100, EARLY: 1}, TENTH))
    print("Only B2 moves, ±0.007 rad:", compare(opposed_phases((0, 0, 0, -0.007)), y))
    print("Fixed levels, minimum overlap and maximum RMS bound:", single_check(y))
    fits = tuple(fit(r, y) for r in (False, True))
    for weights in ({TARGET: 1}, PAIR, FIVE):
        print(weights, "step and rise:", [h.interval(weights) for h in fits])
        print("  separation per unit weight:", margin(fits, weights))
    print("All-frame rivals, original RMS, largest gap and frame:", compare(RIVALS, y))


if __name__ == "__main__":
    main()

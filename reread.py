# SPDX-License-Identifier: GPL-3.0-only
"""Study 3q. Choose one extra reading for a proposed pitch path.

This is a floating-point illustration. See bend.py for the independent
integer check of the duration threshold.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import cos, sin, sqrt, tau

import bend
from dominance import combine, dot, duals
import ringing as r


def rms(x):
    return sqrt(r.dot(x, x))


def project(samples, columns, inverse):
    return combine(columns, [dot(samples, w) for w in inverse])


@lru_cache(None)
def basis():
    """The two old columns followed by the 18 columns in the report."""
    columns = r.columns(r.EXAMPLE, notes=r.KEEP)
    return columns, duals(columns)


def recover(report):
    """Reconstruct the known part after removing the old string.

    Dual vectors take unnormalised inner products. The report uses means.
    """
    columns, inverse = basis()
    if len(report.signed) != len(columns)-2:
        raise ValueError("incomplete report")
    weights = (0., 0., *(len(columns[0])*z for z in report.signed))
    known = combine(inverse, weights)
    left = report.energy-r.dot(known, known)
    if left < -1e-12*report.energy:
        raise ValueError("readings exceed the reported energy")
    return known, sqrt(max(0., left))


@dataclass(frozen=True)
class Query:
    error2: float
    radius: float
    gain: float
    direction: tuple | None

    def bounds(self, reading=None, direction=None):
        """RMS limits for this fit. An optional different direction must
        have unit RMS and be orthogonal to the entire original basis.
        """
        centre = self.error2
        margin = 2*self.gain*self.radius
        if reading is not None and self.direction is not None:
            overlap = 1. if direction is None else r.dot(self.direction, direction)
            centre -= 2*self.gain*overlap*reading
            left = max(0., self.radius**2-reading**2)
            margin = 2*self.gain*sqrt(left*max(0., 1-overlap**2))
        return (sqrt(max(0., centre-margin)),
                sqrt(max(0., centre+margin+self.radius**2)))


def query(report, pair):
    """One new unit-RMS measurement, chosen without seeing the waveform."""
    columns, inverse = basis()
    if len(pair) != 2 or any(len(x) != len(columns[0]) for x in pair):
        raise ValueError("supply two columns on the four selected windows")
    known, radius = recover(report)
    model = [*columns[:2], *pair]
    fit = project(known, model, duals(model))
    leftover = combine((known, fit), (1, -1))
    missing = combine((fit, project(fit, columns, inverse)), (1, -1))
    gain = rms(missing)
    # For a nominal path there is nothing to read. Avoid amplifying
    # projection roundoff and keep the original bounds in that case.
    direction = tuple(v/gain for v in missing) if gain > 1e-12*rms(known) else None
    return Query(r.dot(leftover, leftover), radius, gain, direction)


def smooth_pair(cents=1, start=30, end=210):
    """The smooth bend in Study 3p, with a choice of tuning and gate."""
    note = r.Note(0, start, end)
    _, _, a, b = r.columns(r.EXAMPLE, cents, (note,))
    pair = [[], []]
    for x, y, i in zip(a, b, bend.FRAMES):
        angle = tau*bend.smooth_phase(i)/bend.T
        pair[0].append(x*cos(angle)-y*sin(angle))
        pair[1].append(y*cos(angle)+x*sin(angle))
    return pair


def menu(report):
    return {(c, a, b): query(report, smooth_pair(c, a, b))
            for c in (0, 1, 2) for a in (30, 60) for b in (180, 210)}


def shared(queries):
    """Find the leading direction of this menu's missing fit components.

    Power iteration on the small Gram matrix. A Rayleigh quotient above
    half the trace separates the first eigenvalue from all the others.
    """
    rows = [tuple(q.gain*x for x in q.direction) for q in queries if q.direction is not None]
    if not rows:
        raise ValueError("no missing directions")
    gram = [[r.dot(x, y) for y in rows] for x in rows]
    trace = sum(row[i] for i, row in enumerate(gram))
    v = [1./sqrt(len(rows))]*len(rows)
    for _ in range(80):
        u = [dot(row, v) for row in gram]
        value = dot(v, u)
        residual = sqrt(sum((x-value*y)**2 for x, y in zip(u, v)))
        if value > .51*trace and residual < 1e-13*trace:
            return combine(rows, [a/sqrt(value) for a in v]), value/trace
        size = sqrt(dot(u, u))
        if not size:
            break
        v = [x/size for x in u]
    raise ArithmeticError("could not isolate the leading direction of this menu")


if __name__ == '__main__':
    reader = r.Reader(r.EXAMPLE)
    y = r.observations()
    pair = smooth_pair()
    q = query(reader.measure(y), pair)
    print("RMS of the missing part of the proposed fit", q.gain)
    model = [*basis()[0][:2], *pair]
    first, second = [combine((y, q.direction), (1, amount)) for amount in (.003, -.003)]
    for sound in (first, second):
        check = query(reader.measure(sound), pair)
        value = r.dot(sound, check.direction)
        fit = project(sound, model, duals(model))
        print("Before", check.bounds())
        print("After reading", round(value, 6), check.bounds(value))
        print("Direct fit", rms(combine((sound, fit), (1, -1))))

    queries = menu(reader.measure(second))
    open_cases = {k: case for k, case in queries.items()
                  if case.bounds()[0] <= .11 < case.bounds()[1]}
    focus = queries[1, 30, 210].direction
    w, share = shared(queries.values())
    print("Share of squared linear uncertainties removed", share)
    for k, case in open_cases.items():
        print(k, "shared", case.bounds(r.dot(w, second), w),
              "focused", case.bounds(r.dot(focus, second), focus))
    # Reflect the second completion in the common measurement direction.
    v = combine((second, y), (1, -1))
    twin = combine((y, w, v), (1, 2*r.dot(w, v), -1))
    print("Reflected fit", rms(combine((twin, project(twin, model, duals(model))), (1, -1))))

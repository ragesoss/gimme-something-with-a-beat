# SPDX-License-Identifier: GPL-3.0-only
"""A slide across a ringing partial. See studies/03o-ringing.md.

Times and window starts are in milliseconds. All inner products are means
on the retained samples. Run with --write to refresh the listening room.
"""
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
import json
from math import asin, cos, exp, fsum, hypot, sin, sqrt, tau
from pathlib import Path
import sys
from typing import NamedTuple


RATE = 24_000
WINDOW = 30
SIZE = RATE * WINDOW // 1000
STARTS = tuple(range(0, 240, WINDOW))
D6 = 440 * 2**(17/12)


class Note(NamedTuple):
    slope: int  # Hz per second at the observed partial
    onset: int
    stop: int


SLOPES = (-170, 0, 170)
NOTES = tuple(Note(*h) for h in product(SLOPES, (30, 60), (180, 210)))
KEEP = tuple(h for h in NOTES if h[1:] != (60, 210))
INDEX = {h: 2*j for j, h in enumerate(NOTES)}
EXAMPLE = (30, 60, 150, 180)


def times(plan):
    return tuple((start*RATE//1000 + j)/RATE for start in plan for j in range(SIZE))


def gate(h, t):
    return max(0., min(1., (1000*t-h.onset)/5, (h.stop-1000*t)/5))


def columns(plan, cents=1, notes=NOTES):
    """Old ring then one cosine/sine pair per note. Common decay from t=0."""
    t = times(plan)
    x = tuple(u - .120 for u in t)
    decay = tuple(exp(-u) for u in t)

    def pair(hz, rate):
        angles = [tau*(hz + rate*u/2)*u for u in x]
        return tuple(tuple(d*fn(a) for d, a in zip(decay, angles)) for fn in (cos, sin))

    result = list(pair(D6, 0))
    upper = {p: pair(D6*2**(cents/1200), p) for p in {h.slope for h in notes}}
    for h in notes:
        w = [gate(h, u) for u in t]
        result.extend(tuple(g*v for g, v in zip(w, col)) for col in upper[h.slope])
    return result


def dot(x, y):
    return fsum(a*b for a, b in zip(x, y))/len(x)


@lru_cache(maxsize=16)
def window_gram(start, cents):
    cols = columns((start,), cents)
    return tuple(tuple(dot(x, y) for y in cols) for x in cols)


def solve(G, i, x, y):
    """Two coefficients for the column pair starting at i in a Gram matrix."""
    a, b, d = G[i][i], G[i][i+1], G[i+1][i+1]
    if max(abs(a), abs(d)) < 1e-14:
        # Silent on every window, or identical to the projected-out ring.
        return 0., 0.
    det = a*d-b*b
    if det <= 1e-12*(a+d)**2:
        raise ArithmeticError("unresolved rank in a quadrature pair")
    return (d*x-b*y)/det, (a*y-b*x)/det


def remove(G, row, i):
    """Inner products after projecting away the two columns at i."""
    a, b = solve(G, i, *row[i:i+2])
    return tuple(z-a*x-b*y for z, x, y in zip(row, G[i], G[i+1]))


def least_gain(u, v, i):
    """Square root of the smaller eigenvalue of a 2 by 2 Gram block."""
    small = (u[i]+v[i+1]-hypot(u[i]-v[i+1], u[i+1]+v[i]))/2
    return sqrt(max(0., small))


@dataclass(frozen=True)
class Report:
    energy: float
    signed: tuple


class Reader:
    """Fixed instruments and windows. Only the report depends on the sound."""

    def __init__(self, plan=STARTS, cents=1):
        self.plan, self.cents = tuple(plan), cents
        if not self.plan or len(set(self.plan)) != len(self.plan) or set(self.plan)-set(STARTS):
            raise ValueError("choose distinct 30 ms windows")
        blocks = [window_gram(s, cents) for s in self.plan]
        self.raw = tuple(tuple(fsum(cell)/len(blocks) for cell in zip(*rows))
                         for rows in zip(*blocks))
        self.G = tuple(remove(self.raw, row, 0)[2:] for row in self.raw[2:])

    def measure(self, y):
        """18 signed readings and the remaining energy after fitting D3."""
        if len(y) != len(self.plan)*SIZE:
            raise ValueError("supply exactly the selected samples, in window order")
        old_c, old_s, *cols = columns(self.plan, self.cents, KEEP)
        a, b = solve(self.raw, 0, dot(y, old_c), dot(y, old_s))
        residual = tuple(v-a*c-b*s for v, c, s in zip(y, old_c, old_s))
        return Report(dot(residual, residual), tuple(dot(residual, col) for col in cols))

    def errors(self, report):
        """Minimum RMS error for every explanation, including the old ring alone."""
        if len(report.signed) != 2*len(KEEP):
            raise ValueError("incomplete report")
        z = {h: report.signed[2*j:2*j+2] for j, h in enumerate(KEEP)}
        for p in SLOPES:
            z[Note(p, 60, 210)] = tuple(a+b-c for a, b, c in zip(
                z[p, 30, 210], z[p, 60, 180], z[p, 30, 180]))
        result = {None: sqrt(report.energy)}
        for h, (x, y) in z.items():
            a, b = solve(self.G, INDEX[h], x, y)
            result[h] = sqrt(max(0., report.energy-a*x-b*y))
        return result

    def limit(self, h, rival):
        """First RMS error at which a unit note can share a report with a rival."""
        i, j = INDEX[h], INDEX[rival]
        u = remove(self.G, self.G[i], j)
        v = remove(self.G, self.G[i+1], j)
        # The unit is the undamped peak at this note's onset.
        return exp(h.onset/1000)*least_gain(u, v, i)/2

    def clearance(self, report, budget):
        """Below each positive Hz bound the corresponding note still cannot fit.

        The pitch error may vary throughout the gesture. The phase never resets.
        A zero bound gives no exclusion. The old string stays calibrated.
        """
        times_s = times(self.plan)
        errors = self.errors(report)
        radius = errors[None]
        bounds = {}
        for h, i in INDEX.items():
            sigma = least_gain(self.G[i], self.G[i+1], i)
            if errors[h] <= budget or sigma == 0:
                bounds[h] = 0.
                continue
            weights = [(exp(-t)*gate(h, t))**2 for t in times_s]
            centre = dot(weights, times_s)*len(times_s)/fsum(weights)
            spread = fsum(w*(t-centre)**2 for w, t in zip(weights, times_s))
            cost = tau*sqrt(spread/len(times_s))
            gap = asin(min(1., errors[h]/radius)) - asin(budget/radius)
            bounds[h] = sigma*sin(gap)/cost
        return bounds

    def limits(self):
        pitch = timing = (float('inf'),)
        for h, k in product(NOTES, repeat=2):
            if h == k:
                continue
            case = (self.limit(h, k), h, k)
            if h.slope != k.slope:
                pitch = min(pitch, case)
            if h[1:] != k[1:]:
                timing = min(timing, case)
        return pitch, timing


def survey(cents):
    return {plan: Reader(plan, cents).limits() for plan in combinations(STARTS, 4)}


def observations(plan=EXAMPLE):
    old, _, held, _, up_c, up_s = columns(plan, notes=(Note(0, 30, 180), Note(170, 60, 210)))
    return [b + .5*u + .2*v + .1*w for b, u, v, w in zip(old, held, up_c, up_s)]


def disputed(plan=EXAMPLE):
    """An intentionally ambiguous report. The same total error buys every comparison."""
    reader = Reader(plan)
    errors = reader.errors(reader.measure(observations(plan)))
    # Express the norm in units of sqrt(4 * SIZE), even with an extra window.
    return {h: rms*sqrt(len(plan)/4) for h, rms in errors.items()}


def longer_note():
    """180 ms rival. A smooth frequency transition from -1 to +5 Hz
    between 140 and 150 ms has the same integral outside that gap as a
    step at 145 ms. No sample of EXAMPLE is inside the transition.
    """
    result = []
    for t in times(EXAMPLE):
        q = tau*D6*(t-.120)
        phase = q*2**(1/1200) + tau*(-t + 6*max(0., t-.145))
        old = 1.1371*cos(q) + .3102*sin(q)
        high = .2344*cos(phase) - .4929*sin(phase)
        result.append(exp(-t)*(old+gate(Note(0, 30, 210), t)*high))
    return result


def javascript(tables):
    sections = []
    for cents, table in tables.items():
        rows = []
        for plan, (pitch, timing) in table.items():
            row = [plan, round(pitch[0], 8), round(timing[0], 8), *pitch[1:], *timing[1:]]
            rows.append(json.dumps(row))
        sections.append(f'  "{cents}": [\n    ' + ',\n    '.join(rows) + '\n  ]')
    return ("// SPDX-License-Identifier: GPL-3.0-only\n"
            "// Generated by ringing.py --write. Windows, two limits, pitch pair, timing pair.\n"
            "const ringingScores = {\n" + ',\n'.join(sections) + "\n};\n")


def main():
    print("Fixed error budget 0.11 times the square root of 2880")
    for extra in [(), (0,), (90,), (120,), (210,)]:
        scores = disputed(EXAMPLE + extra)
        print("additional window", extra, "fits",
              [(h, round(e, 6)) for h, e in scores.items() if e <= .11])
    reader = Reader(EXAMPLE)
    y = observations()
    bounds = reader.clearance(reader.measure(y), .11)
    print("Duration protected below (Hz)",
          min((bound, h) for h, bound in bounds.items() if h.stop-h.onset != 150))
    diff = [x-z for x, z in zip(y, longer_note())]
    print("180 ms rival at 5 Hz allowance, RMS error", sqrt(dot(diff, diff)))
    tables = {c: survey(c) for c in (0, 1)}
    for cents, table in tables.items():
        print(f"Midpoint separation {cents} cent(s), {len(table)} plans")
        for name, which in [('pitch', lambda p, t: p), ('timing', lambda p, t: t),
                            ('joint', min)]:
            plan = max(table, key=lambda s: which(*table[s])[0])
            p, t = table[plan]
            print(f"{name:6} {plan}  pitch {p[0]:.8f}  timing {t[0]:.8f}")
            print("  limiting pair", *which(p, t)[1:])
    if '--write' in sys.argv:
        Path(__file__).with_name("ringing_scores.js").write_text(javascript(tables))


if __name__ == "__main__":
    main()

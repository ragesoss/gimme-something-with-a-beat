# SPDX-License-Identifier: GPL-3.0-only
"""A stored tail and a one-pass listener for Study 3r.

Only the family in the study is covered. The executable examples use floats.
Run buffer_bounds.py for independent integer enclosures of the guarantees.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import atan2, cos, floor, hypot, pi, sin, sqrt

from dominance import combine, dot, duals
import reread as rr
import ringing as r

SIZE = .241
RADIUS = .003
LIMIT = .11
MARGIN = .0001
N = 2880
PILOT = 840   # Samples 720 through 1559, before 65 ms
TAIL = 1430   # Samples 3610 through 5039
BASE = (0, 30, 180)
BANK = 16


def difference(x, y):
    return tuple(a-b for a, b in zip(x, y, strict=True))


def unit(x):
    size = rr.rms(x)
    return tuple(v/size for v in x)


def off(x, cols, inverse):
    return difference(x, rr.project(x, cols, inverse))


def orthogonal_pair(pair):
    """Orthonormalize in cosine, sine order with RMS normalization."""
    x, y = pair
    h = unit(x)
    return h, unit(combine((y, h), (1., -r.dot(h, y))))


def solve_pair(columns, rhs):
    a, d = columns
    x, y = rhs
    det = a[0]*d[1]-a[1]*d[0]
    return (x*d[1]-y*d[0])/det, (a[0]*y-a[1]*x)/det


def index(note):
    return 2+2*r.KEEP.index(note)


@dataclass(frozen=True)
class Tail:
    """Two basis rows for taking a single weighted sum over a suffix."""
    rows: tuple
    offsets: tuple  # correlations of each extension with the held pair
    lost: tuple     # prefix leftovers used to check the bound

    def correction(self, direction, known):
        return dot(direction, [dot(row, known) for row in self.offsets])


@dataclass(frozen=True)
class Estimate:
    centre: float   # squared RMS
    width: float    # maximum absolute error of centre
    choice: int | None = None

    def bounds(self):
        return sqrt(max(0., self.centre-self.width)), sqrt(self.centre+self.width)

    def durations(self, margin=0.):
        """Return None if undecided. Pass MARGIN only under the study's promise."""
        low, high = self.bounds()
        admit = low <= LIMIT-margin
        reject = high >= LIMIT+margin
        if admit == reject:
            return None
        return (150, 180) if admit else (150,)


class Listener:
    """Precomputations depend on the proposed gestures, never the performance."""

    def __init__(self):
        self.columns, inverse = rr.basis()
        old = self.columns[:2]
        self.raw = [[r.dot(x, z) for z in old] for x in old]
        self.correlations = [[r.dot(x, z) for z in old] for x in self.columns[2:]]
        low_dual = duals(old)
        held = self.columns[index(BASE):index(BASE)+2]
        self.H = orthogonal_pair([off(x, old, low_dual) for x in held])
        self.U = orthogonal_pair([off(x, old, low_dual) for x in rr.smooth_pair(2)])
        self.G = [[r.dot(h, u) for h in self.H] for u in self.U]
        self.T = [off(combine(self.U, [r.dot(h, u) for u in self.U]),
                      self.columns, inverse) for h in self.H]
        self.signed = [[r.dot(h, x) for h in self.H] for x in self.columns[2:]]
        # Differences obtainable from the running sums by 65 ms.
        self.starts = [(index((p, 30, 180))+j, index((p, 60, 180))+j)
                       for p in (-170, 0) for j in range(2)]
        diff = [difference(self.columns[i], self.columns[j]) for i, j in self.starts]
        responses = [[r.dot(x, z) for z in diff] for x in (*old, *self.H)]
        self.pilot_dual = duals(responses)[2:]

    def known(self, report):
        """Recover the two held coordinates. Decline reports outside the family."""
        if len(report.signed) != len(self.signed):
            raise ValueError("incomplete report")
        j = index(BASE)-2
        c = solve_pair(tuple(zip(*self.signed[j:j+2])), report.signed[j:j+2])
        if (abs(hypot(*c)-SIZE) > 1e-9
                or abs(report.energy-SIZE**2-RADIUS**2) > 1e-9
                or max(abs(dot(c, s)-z) for s, z in zip(self.signed, report.signed)) > 1e-9):
            raise ValueError("outside the held-note family of Study 3r")
        return c

    @lru_cache(maxsize=8)
    def weights(self, cut):
        """Fit the missed part on the discarded prefix and extend through the tail."""
        if not PILOT <= cut <= 2040:
            raise ValueError("this prefix needs a different basis")
        cols = [*self.columns[:2]]
        for note in r.KEEP:
            if note.stop == 180:
                cols.extend(self.columns[index(note):index(note)+2])
        inverse = duals([x[:cut] for x in cols])
        old = cols[:2]
        end = [difference(self.columns[index((0, 30, 210))+j],
                          self.columns[index(BASE)+j]) for j in (0, 1)]
        ring = [[r.dot(z, x) for z in old] for x in end]
        rows, offsets, lost = [], [], []
        for t in self.T:
            p = rr.project(t[:cut], cols, inverse)
            cancel = solve_pair(ring, [r.dot(z, p) for z in old])
            p = difference(p, combine(end, cancel))
            offsets.append(tuple(r.dot(h, p) for h in self.H))
            rest = difference(t, p)
            rows.append(rest[cut:])
            lost.append(rest[:cut]+(0.,)*(N-cut))
        return Tail(tuple(rows), tuple(offsets), tuple(lost))

    def estimate(self, known, value, loss, choice=None):
        base = SIZE**2-sum(dot(c, known)**2 for c in self.G)+.985*RADIUS**2
        return Estimate(base-2*SIZE*value, 2*SIZE*RADIUS*loss+.015*RADIUS**2, choice)

    def stored(self, report, tail):
        """Choose one row after the report arrives. No earlier samples required."""
        if len(tail) != TAIL:
            raise ValueError("supply the final 1430 samples")
        known = self.known(report)
        direction = tuple(z/SIZE for z in known)
        weights = self.weights(N-TAIL)
        value = dot(combine(weights.rows, direction), tail)/N
        value += weights.correction(direction, known)
        return self.estimate(known, value, .01481)

    def live(self, samples):
        """One pass, including the original report. Keep no input samples."""
        weights = self.weights(PILOT)
        sums = [0.]*len(self.columns)
        energy = reading = 0.
        choice = None
        for i, sample in enumerate(samples):
            if i >= N:
                raise ValueError("too many samples")
            for j, col in enumerate(self.columns):
                sums[j] += col[i]*sample
            energy += sample*sample
            if i+1 == PILOT:
                partial = [(sums[a]-sums[b])/N for a, b in self.starts]
                x, y = (dot(row, partial) for row in self.pilot_dual)
                choice = floor(BANK*atan2(y, x)/pi+.5) % BANK
                angle = choice*pi/BANK
                direction = cos(angle), sin(angle)
            if i >= PILOT:
                j = i-PILOT
                weight = direction[0]*weights.rows[0][j]+direction[1]*weights.rows[1][j]
                reading += weight*sample
        if choice is None or i+1 != N:
            raise ValueError("incomplete passage")
        raw = [v/N for v in sums]
        low = r.solve(self.raw, 0, *raw[:2])
        signed = tuple(z-dot(low, row) for z, row in zip(raw[2:], self.correlations))
        report = r.Report(energy/N-dot(raw[:2], low), signed)
        known = self.known(report)
        cosine = dot(direction, known)/SIZE
        value = reading/N + weights.correction(direction, known)
        loss = hypot(.00068, .15406*sqrt(max(0., 1-cosine*cosine)))
        return report, self.estimate(known, cosine*value, loss, choice)

    def pair(self):
        """Two passages equal on the last 1429 samples and on the first report."""
        d = (6/sqrt(37), -1/sqrt(37))
        e = combine(self.weights(N-TAIL+1).lost, d)
        f = unit(difference(combine(self.T, d), e))
        shared = combine((self.columns[0], combine(self.H, d), f), (1., SIZE, -RADIUS/6))
        return tuple(combine((shared, unit(e)), (1., sign*RADIUS*sqrt(35)/6))
                     for sign in (1, -1))

    def fixed(self, report, samples):
        """Reference with two fixed sums, available without storing samples."""
        return sqrt(max(0., report.energy-sum(r.dot(samples, x)**2 for x in self.U)))


if __name__ == '__main__':
    listener = Listener()
    for y in listener.pair():
        report, live = listener.live(iter(y))
        stored = listener.stored(report, y[-TAIL:])
        print("Two fixed readings", listener.fixed(report, y))
        for name, estimate in (("Stored", stored), ("Live", live)):
            print(name, estimate.bounds(), estimate.durations(MARGIN))

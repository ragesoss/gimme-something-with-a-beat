# SPDX-License-Identifier: GPL-3.0-only
"""Which string dominates a three-bin measurement? See studies/03b-overlap.md.

Real samples in 16-bit counts. Only the first (mixture) clip is used for
the inference. The separate voices are supplied for listening and checks.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import cos, exp, fsum, hypot, sin, sqrt, tau
from pathlib import Path
import struct
import wave

RATE = 24_000
FRAME = 2048
BINS = (37, 38, 39)
MODES = ((440, 4), (440, 1))  # Hz and inverse seconds, target then partner
RMS = 25
SHORT = FRAME
LONG = 4*FRAME


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b))


def norm(a):
    return sqrt(dot(a, a))


def combine(vectors, weights):
    return tuple(dot(row, weights) for row in zip(*vectors))


def times(n):
    return tuple((j-n//2)/RATE for j in range(n))


def read(ms, n):
    """A centred block inside the unfaded part of the first clip only."""
    first = round(ms*RATE/1000)-n//2
    if n < FRAME or n % 2 or first < 192 or first+n > 3*RATE//2-192:
        raise ValueError("need an even block inside the unfaded mixture")
    with wave.open(str(Path(__file__).parent/"audio"/"03-overlap.wav"), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, RATE):
            raise ValueError("unexpected WAV format")
        f.setpos(first)
        return struct.unpack(f"<{n}h", f.readframes(n))


@lru_cache(maxsize=4)
def band(n):
    """Real and imaginary rows of the three Hann-windowed Fourier bins."""
    if n < FRAME or n % 2:
        raise ValueError("the block must contain a centred Fourier frame")
    pad = (0.,)*((n-FRAME)//2)
    angles = [tau*j/FRAME for j in range(FRAME)]
    return tuple(pad + tuple((0.5-0.5*cos(x))*func(-k*x) for x in angles) + pad
                 for k in BINS for func in (cos, sin))


def observe(y):
    return tuple(dot(row, y) for row in band(len(y)))


def design(n, modes=MODES, slopes=False):
    """Cosine, sine, and optionally their products with scaled time."""
    t = times(n)
    cols = []
    for f, g in modes:
        pair = [tuple(exp(-g*u)*func(tau*f*u) for u in t) for func in (cos, sin)]
        cols.extend(pair)
        if slopes:
            cols.extend(tuple(x*u*RATE/n for x, u in zip(col, t)) for col in pair)
    return tuple(cols)


def duals(cols):
    """Minimum-norm dual vectors via twice-orthogonalised thin QR.

    These examples use full-rank problems. Decline a small pivot instead
    of discarding a direction and claiming a finite bound for that fit.
    """
    q, r = [], []
    largest = max(map(norm, cols))
    for col in cols:
        v = col
        coeff = [0.]*len(q)
        for _ in range(2):
            for i, row in enumerate(q):
                amount = dot(v, row)
                coeff[i] += amount
                v = tuple(x-amount*y for x, y in zip(v, row))
        size = norm(v)
        if size <= 1e-10*largest:
            raise ValueError("unresolved rank. Inspect the null space before using a cutoff")
        r.append(coeff+[size])  # columns of R
        q.append(tuple(x/size for x in v))
    rows = [None]*len(q)
    for j in reversed(range(len(q))):
        v = q[j]
        for k in range(j+1, len(q)):
            v = tuple(x-r[k][j]*y for x, y in zip(v, rows[k]))
        rows[j] = tuple(x/r[j][j] for x in v)
    return tuple(rows)


@lru_cache(maxsize=6)
def operators(n, modes, slopes):
    cols = design(n, modes, slopes)
    return cols, duals(cols), tuple(observe(col) for col in cols)


@dataclass(frozen=True)
class Fit:
    modes: tuple
    slopes: bool
    coeff: tuple
    residual: float
    budget: float
    power: float
    h: tuple   # observed-band functional on a waveform, normalised
    w: tuple   # minimum-norm functional on mixture samples
    margin: float

    @property
    def width(self):
        return norm(self.w)*sqrt(max(0, self.budget**2-self.residual**2))

    @property
    def tie_rms(self):
        """Least permissible RMS error at which a tie is attainable."""
        gain = norm(self.w)
        if gain == 0:
            return float("inf")
        return hypot(self.residual, self.margin/gain)/sqrt(len(self.w))

    def endpoint(self, sign):
        """Attaining coefficient vector for the lower (-1) or upper (+1) end."""
        _, rows, _ = operators(len(self.w), self.modes, self.slopes)
        length = norm(self.w)
        if length == 0:
            return self.coeff
        scale = sign*sqrt(max(0, self.budget**2-self.residual**2))/length
        return tuple(c+scale*dot(row, self.w) for c, row in zip(self.coeff, rows))


def fit(y, modes=MODES, slopes=False, rms=RMS):
    """Sharp interval for (partner power - residual power) / measured power."""
    n = len(y)
    if len(modes) != 2 or rms < 0:
        raise ValueError("expected two modes and a nonnegative RMS tolerance")
    z = observe(y)
    power = dot(z, z)
    if power == 0:
        raise ValueError("no measured power in the band")
    cols, rows, responses = operators(n, modes, slopes)
    coeff = tuple(dot(row, y) for row in rows)
    residual = sqrt(fsum((x-v)**2 for x, v in zip(y, combine(cols, coeff))))
    budget = rms*sqrt(n)
    if residual > budget:
        raise ValueError("the model is incompatible with the error budget")
    h = combine(band(n), [2*x/power for x in z])
    half = len(cols)//2
    w = combine(rows[half:], [2*dot(z, v)/power for v in responses[half:]])
    return Fit(modes, slopes, coeff, residual, budget, power, h, w, dot(y, w)-1)


def uncertain(result, hz=0.01, decay=0.02):
    """Outer radii for continuous frequency and rate intervals.

    First radius compares the partner to the measured residual. Second
    compares the two actual modelled stems with the error set aside.
    """
    if result.slopes or min(hz, decay) < 0:
        raise ValueError("requires pure exponentials and nonnegative uncertainties")
    n = len(result.w)
    cols, rows, responses = operators(n, result.modes, False)
    t = times(n)
    d = hypot(tau*hz, decay)
    changes, biases = [], []
    for j, (_, g) in enumerate(result.modes):
        a = [w-j*h for w, h in zip(result.w, result.h)]
        env = [exp(-g*u+decay*abs(u)) for u in t]
        changes.append(d*norm([u*v for u, v in zip(t, env)]))
        # Keep the signed first derivative, then bound the Taylor remainder.
        at = [x*u for x, u in zip(a, t)]
        first = hypot(*(dot(at, col) for col in cols[2*j:2*j+2]))
        second = fsum(abs(x)*u*u*v for x, u, v in zip(a, t, env))
        biases.append(d*first+d*d*second/2)
    q = sqrt(fsum(dot(row, row) for row in rows))
    if q*norm(changes) >= 1:
        return float("inf"), float("inf")
    cap = (norm(result.coeff)+q*result.budget)/(1-q*norm(changes))
    width = norm(result.w)*result.budget + cap*norm(biases)
    # Parseval for real samples and three positive, non-Nyquist bins.
    op = sqrt(FRAME/2)
    target = cap*(sqrt(fsum(dot(v, v) for v in responses[:2]))+op*changes[0])
    error = op*result.budget
    return width, width+(2*error*target+error*error)/result.power


def slope_budget(y, limit, modes=MODES, rms=RMS):
    """Bound the margin for two complex slopes of norm <= limit counts/s.

    Also construct a feasible competing pair for this example by pointing
    both slopes against the margin and refitting the constant amplitudes.
    The bound holds even when that particular competitor is infeasible.
    """
    if limit < 0:
        raise ValueError("negative slope cap")
    r = fit(y, modes, rms=rms)
    cols, rows, _ = operators(len(y), modes, False)
    t = times(len(y))
    slopes, sensitivity = [], 0
    for j in (0, 1):
        a = [(j*h-w)*u for h, w, u in zip(r.h, r.w, t)]
        b = [dot(a, col) for col in cols[2*j:2*j+2]]
        sensitivity += norm(b)
        # Leave a tiny slack for the numerical witness in both constraints.
        length = norm(b)
        slopes.extend(-limit*0.999999*x/length if length else 0. for x in b)

    lower = r.margin - norm(r.w)*r.budget - limit*sensitivity
    movement = [x*u for x, u in zip(combine(cols, slopes), t)]
    adjusted = [x-u for x, u in zip(y, movement)]
    coeff = [dot(row, adjusted) for row in rows]
    rss = fsum((x-v)**2 for x, v in zip(adjusted, combine(cols, coeff)))
    if rss > r.budget**2:
        return lower, None
    # The score still uses the original measured bins. Spend almost all
    # remaining residual allowance along the original minimum-norm dual.
    amount = 0.99999*sqrt(r.budget**2-rss)/norm(r.w) if norm(r.w) else 0.
    centre = [x-amount*dot(row, r.w) for x, row in zip(coeff, rows)]
    return lower, (centre, slopes)


def stems(n, model, modes=MODES):
    """Turn centre quadratures and quadrature slopes into two time signals."""
    cols = design(n, modes)
    centre, slopes = model
    t = times(n)
    return tuple([x*(centre[i]+u*slopes[i])+v*(centre[i+1]+u*slopes[i+1])
                  for x, v, u in zip(cols[i], cols[i+1], t)]
                 for i in (0, 2))


def verdict(margin, width):
    if margin > width:
        return "B"
    if margin < -width:
        return "A"
    return "open"


def exchange(ms=550, n=LONG, slope=1.5):
    """Explicit rival for the demo, using known synthesis values only here."""
    y = read(ms, n)
    a, b = [], []
    for u in times(n):
        t = u+ms/1000
        shift = 800*cos(tau*440*u)
        a.append(10000*exp(-4*t)*cos(tau*440*t) + shift*exp(-4*u)*(1+slope*u))
        b.append(3500*exp(-t)*cos(tau*440*t+0.3) - shift*exp(-u)*(1-slope*u))
    return y, a, b


def compare(y, a, b):
    """RMS discrepancy, observed-residual share and clean-stem share."""
    rms = sqrt(fsum((v-x-u)**2 for v, x, u in zip(y, a, b))/len(y))
    z, target, partner = map(observe, (y, a, b))
    p = dot(partner, partner)
    r = fsum((x-u)**2 for x, u in zip(z, partner))
    return rms, p/(p+r), p/(p+dot(target, target))


def main():
    print("ms  2048 fixed  8192 fixed  uncertain  stems  long margin and three radii")
    for ms in range(200, 601, 50):
        short = fit(read(ms, SHORT))
        r = fit(read(ms, LONG))
        widths = (r.width, *uncertain(r))
        print(ms, f"{verdict(short.margin, short.width):>8}",
              *(f"{verdict(r.margin, v):>10}" for v in widths),
              f"{r.margin:+.5f}", *(f"{v:.5f}" for v in widths))
    for n in (SHORT, LONG):
        for slopes in (False, True):
            r = fit(read(550, n), slopes=slopes)
            print(n, "free slopes" if slopes else "fixed envelopes",
                  f"tie at {r.tie_rms:.5f} counts RMS")
        print("Explicit slope exchange, RMS and two partner shares", compare(*exchange(n=n)))
    y = read(550, LONG)
    for limit in (487, 488):
        lower, model = slope_budget(y, limit)
        print("Slope limit", limit, "lower bound", lower)
        if model is not None:
            print("    feasible pair, RMS and two shares", compare(y, *stems(LONG, model)))


if __name__ == "__main__":
    main()

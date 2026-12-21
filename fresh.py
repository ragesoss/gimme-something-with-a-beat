# SPDX-License-Identifier: GPL-3.0-only
"""Four readings around a possible new note. See studies/03a-fresh.md.

All signals are synthetic. No data from a microphone is needed. Units are
seconds, Hz and amplitudes relative to the bound at the comparison centre.
"""

from math import asin, comb, cos, fsum, hypot, isclose, pi, sin, sinh, sqrt, tau
from pathlib import Path
import struct
import wave

import bridge
from phrase import RATE

F = 440
FREQUENCIES = bridge.pitches(bridge.A, F)
BAND = 0.85
INNER_BAND = 0.24  # largest inner detuning in the four-interval example
HOP = 600
T = HOP / RATE  # 11 cycles
SCALE = 10000
EPS = 0.5 / SCALE
HALF = RATE  # a second either side of each impact
GAP = RATE // 5
GUARD = HOP//2  # discard the central 12.5 ms either side
LAG = RATE//1000  # impact may miss the grid by one millisecond
CENTRES = (262, 276)  # two four-reading tests about a quarter-cycle apart


def spread(band=BAND, spacing=T):
    """Maximum |sin| across the allowed band."""
    return sin(min(pi/2, tau*band*spacing))


def contrast(pairs, weights):
    """Pairs are (earlier, later), nearest to the centre first."""
    if len(pairs) != len(weights):
        raise ValueError("supply one weight per pair")
    return fsum(w*(y-x) for w, (x, y) in zip(weights, pairs))


def inner_peak(s, inner):
    """The second extremum is at -s/2 on the full band, or at -p with a gap."""
    if inner is None:
        return s/2
    if not 0 < inner <= s/2 or s >= sqrt(0.5):
        raise ValueError("the gap formula requires 0 < p <= s/2 and s < 1/sqrt(2)")
    return inner


def optimal_four(s, budget=1, noise=EPS, *, inner=None):
    """Weights and sharp steady-tone error. With inner=p the allowed |u|
    must omit (p, sqrt(s²-sp+p²)), and include p and s. See Study 3a.
    """
    if not (0 <= s <= 1 and budget >= 0 and noise >= 0):
        raise ValueError("s must be in [0,1] and budgets nonnegative")
    p = inner_peak(s, inner)
    if s >= sqrt(0.5):
        return (0.75, 0.25), 2*(budget*sqrt(0.5)+noise)
    if noise >= budget*s*(1-2*s*s):
        return (1, 0), 2*(budget*s+noise)
    c = 1/(2-4*(s*s-s*p+p*p))
    peak = 4*c*s*p*(s-p)
    return (1+c, -c), 2*(budget*peak + noise*(1+2*c))


def witness(s, budget=1, noise=EPS, *, inner=None):
    """Attaining odd nuisance. Return (sine coordinate, amplitude) terms
    and the two errors on the positive side. Reflect the errors oddly.
    """
    p = inner_peak(s, inner)
    if s >= sqrt(0.5):
        return [(sqrt(0.5), budget)], (noise, noise)
    g = 2*s*(1-2*s*s)
    if noise >= budget*g/2:
        return [(s, budget)], (noise, noise-budget*g)
    h = 2*p*(1-2*p*p)
    positive = (2*noise+budget*h)/(g+h)
    return [(s, positive), (-p, budget-positive)], (noise, -noise)


def powers(m, band=BAND, spacing=T, decay=0, budget=1, noise=EPS):
    """Odd-power contrast for a sum of possibly decaying tones."""
    if m < 1 or min(band, decay, budget, noise) < 0 or spacing <= 0:
        raise ValueError("check number of pairs, spacing and uncertainty budgets")
    if not isclose(F*spacing, round(F*spacing), rel_tol=0, abs_tol=1e-12):
        raise ValueError("spacing must cover a whole number of carrier cycles")
    n = 2*m-1
    scale = comb(n-1, m-1)
    weights = tuple((-1)**k * comb(n, m-1-k)/scale for k in range(m))
    rho = hypot(spread(band, spacing), sinh(decay*spacing))
    error = 2*(budget*rho**n + noise)*4**(m-1)/scale
    return weights, error


def unit_responses(centre, model, weights=None):
    """Contrast from a kick of unit strength to each string in turn."""
    w = weights if weights is not None else optimal_four(spread())[0]
    at_modes = [sum(a*cos(tau*f*(centre/RATE+k*T)) for a, k in zip(w, (1, 3)))
                for f in FREQUENCIES]
    return tuple(fsum(a*c for a, c in zip(at_modes, bridge.coefficients(model, h)))
                 for h in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


def distance(row):
    """Distance of the convex hull of a list of real numbers from zero."""
    return max(0, min(row), -max(row))


def worst_kick(centre, weights=None):
    """Minimum absolute response for any nonnegative unit kick on A or B."""
    return min(distance(unit_responses(centre, m, weights)) for m in (bridge.A, bridge.B))


def best_centre():
    """Optimise only the common sample offset, keeping a 12.5 ms guard."""
    return max(range(GUARD-HOP, HOP-GUARD+1), key=worst_kick)


def blind_spots():
    """Relative centres where instrument A alone can hide a kick."""
    out = []
    for k in range(GUARD-HOP, HOP-GUARD+1):
        row = unit_responses(k, bridge.A)
        if min(row) < -0.0001 and max(row) > 0.0001:
            out.append(k)
    return out


def timing_bound(centres=CENTRES, lag=LAG, divisions=8):
    """A lower bound valid between clock ticks too. See Study 3a.

    For each short interval, choose a centre that keeps all three strings
    on the same side of zero at both endpoints for each instrument.
    Linear interpolation then costs at most max |second derivative| h²/8.
    """
    if lag < 0 or divisions < 1 or not centres or max(map(abs, centres))+lag > HOP-GUARD:
        raise ValueError("check subdivisions and the gap about the possible impact")

    if lag == 0:
        return max(map(worst_kick, centres)), 0

    def margin(centre, left, right):
        return min(distance(unit_responses(centre-left, model)
                            + unit_responses(centre-right, model))
                   for model in (bridge.A, bridge.B))

    lower = min(max(margin(c, j/divisions, (j+1)/divisions) for c in centres)
                for j in range(-lag*divisions, lag*divisions))
    weights, _ = optimal_four(spread())
    # The absolute modal weights of a unit kick sum to at most 1.
    curvature = sum(map(abs, weights))*(tau*max(FREQUENCIES)/RATE)**2
    return lower, curvature/(8*divisions**2)


def edge_pair(t, struck):
    """Two different waveforms giving four identical ideal readings.

    The example has zero sample noise. Generate the second history with
    the negative of the nuisance, a central tone and a fresh central tone.
    """
    s = spread()
    terms, _ = witness(s, noise=0)
    old = sum(b*sin((tau*F+asin(u)/T)*t) for u, b in terms)
    if not struck:
        return old
    _, error = optimal_four(s, noise=0)
    return -old + (error if t >= 0 else -error)*cos(tau*F*t)


def listen_parts():
    """First the collision, then unchanged and freshly struck direct bridge."""
    # The first impulse of (1/2, 1/2, 1/2) arrived three seconds ago.
    old = bridge.coefficients(bridge.A, (1, 1, 1))
    for struck in (False, True):
        yield [round(SCALE*edge_pair(n/RATE, struck)) for n in range(-HALF, HALF)]
    for struck in (False, True):
        yield [round(SCALE*sum(a*(0.5*cos(tau*f*(n/RATE+3)) +
                                  (cos(tau*f*n/RATE) if struck and n >= 0 else 0))
                              for a, f in zip(old, FREQUENCIES)))
               for n in range(-HALF, HALF)]


def read_pairs(samples, centre, m=2):
    if m < 1 or centre-(2*m-1)*HOP < 0 or centre+(2*m-1)*HOP >= len(samples):
        raise ValueError("missing a sample")
    return [(samples[centre-k*HOP]/SCALE, samples[centre+k*HOP]/SCALE)
            for k in range(1, 2*m, 2)]


def wav_parts():
    with wave.open(str(Path(__file__).parent/"audio"/"03-fresh.wav"), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, RATE):
            raise ValueError("unexpected WAV format")
        for j in range(4):
            f.setpos(j*(2*HALF+GAP))
            yield struct.unpack(f"<{2*HALF}h", f.readframes(2*HALF))


def main():
    s = spread()
    weights, error = optimal_four(s)
    print(f"Four readings: s={s:.8f}, weights={weights}")
    print(f"One pair {2*(s+EPS):.8f}, cubic {powers(2)[1]:.8f}, optimal {error:.8f}")
    print(f"Sharp guaranteed separation for a fresh cosine above {2*error:.8f}")
    for divisor in (2, 4):
        _, tighter = optimal_four(spread(BAND/divisor))
        print(f"Band ±{BAND/divisor} Hz, sharp separation above {2*tighter:.9f}")
    print("Pairs, span in ms, power rule bound (decay 0 then 6 per second)")
    for m in range(1, 7):
        print(f"{m}   {round((4*m-2)*T*1000):3d}  {powers(m)[1]:.9f}  "
              f"{powers(m, decay=6)[1]:.9f}")
    shift_best = best_centre()
    print("Centre in frames", shift_best, "worst response", worst_kick(shift_best))
    print("Sufficient total kick above", 2*error/worst_kick(shift_best))
    for model in (bridge.A, bridge.B):
        print("    unit responses", model, unit_responses(shift_best, model))
    spots = blind_spots()
    print("Blind offsets from", spots[0], "to", spots[-1], "largest gap",
          max(b-a for a, b in zip(spots, spots[1:])), "frames")
    lower, loss = timing_bound()
    print("Two centres", CENTRES, "within ±1 ms. Endpoint bound", lower,
          "less interpolation cost", loss)
    print("Sufficient total kick above", 2*error/(lower-loss))
    gaps, smaller = optimal_four(s, inner=spread(INNER_BAND))
    print("Four intervals, weights", gaps, "worst error", smaller)
    print("Sufficient total kick at -286 above", 2*smaller/worst_kick(-286, gaps))
    for i, part in enumerate(wav_parts()):
        if i < 2:
            print("Collision", i+1, [tuple(round(v*SCALE) for v in p)
                                     for p in read_pairs(part, HALF)])
        else:
            print(("Control", "New kick")[i-2])
            for shift in (0, shift_best, *CENTRES):
                pairs = read_pairs(part, HALF+shift)
                near = pairs[0][1]-pairs[0][0]
                value = contrast(pairs, weights)
                print(f"  centre {shift:+4d} frames    near {near:+.4f}    four {value:+.7f}    "
                      + ("reject continuation" if abs(value) > error else "unresolved"))


if __name__ == "__main__":
    main()

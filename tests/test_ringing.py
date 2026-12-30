# SPDX-License-Identifier: GPL-3.0-only
"""Study 3o. Cross-check the short report against time-domain fits."""

from fractions import Fraction as Q
from itertools import combinations
import json
from math import asin, atan2, cos, exp, factorial, pi, sin, sqrt, tau
from pathlib import Path
import unittest

from dominance import combine, dot, duals, norm
import ringing as r


def sound(plan, cents, h=None):
    """Accumulate frequency, starting at phase zero on the first sample.

    Each note uses its own decay clock. Neither the phase reference nor
    the two absolute gains are taken from the reader's template bank.
    """
    slope, start, stop = h or (0, 0, 240)
    middle = 440 * 2**((17 + (cents/100 if h else 0))/12)
    c, s, phase = [], [], 0.
    for j in range(5760):
        if 30*(j//720) in plan:
            gain = exp((start*24-j)/24000)
            if h:
                gain *= min(120, max(0, j-start*24), max(0, stop*24-j))/120
            c.append(gain*cos(phase))
            s.append(gain*sin(phase))
        phase += tau*(middle+slope*((j+.5)/24000-.12))/24000
    return c, s


def residual(y, cols, inverse):
    fit = combine(cols, [dot(y, row) for row in inverse])
    return tuple(a-b for a, b in zip(y, fit))


class Ringing(unittest.TestCase):
    def test_rank_certificate(self):
        # A minor inside both the opening windows and the whole observation.
        # Strip the nonzero decay from each row. Approximate every entry by
        # an integer divided by scale, with error below one unit.
        frames = (720, 832, 858, 1006, 1113, 1434, 1439, 1583, 1828, 2155,
                  3600, 3856, 4193, 4320, 4325, 4643, 4648, 4914, 4919, 5036)
        self.assertTrue(all(30*(i//720) in r.EXAMPLE for i in frames))
        scale = 10**6
        frequencies = [Q('1174.65907166'), Q('1175.33777735')]
        for c, f in enumerate(frequencies):
            self.assertLess((f/440)**1200, 2**(1700+c))
            self.assertGreater(((f+Q('1e-8'))/440)**1200, 2**(1700+c))

        def pair(cycles):
            # |x| <= .09 s. Frequency error < 1e-8 Hz. After removing
            # whole turns, using 6.283185307 for 2*pi costs < 1e-9 rad.
            # Total angle error < 1e-8. Taylor remainder < 4^25/25!.
            a = (cycles-round(cycles))*Q('6.283185307')
            return [sum((-1)**(k//2)*a**k/factorial(k) for k in range(j, 25, 2))
                    for j in (0, 1)]

        self.assertLess(Q(4**25, factorial(25))+Q('1e-8'), Q(1, 2*scale))
        for f in frequencies:
            rows = []
            for i in frames:
                x = Q(i-2880, 24000)
                tones = {p: pair(f*x+p*x*x/2) for p in r.SLOPES}
                row = pair(frequencies[0]*x)
                for p, a, b in r.KEEP:
                    gain = Q(max(0, min(120, i-24*a, 24*b-i)), 120)
                    row.extend(gain*z for z in tones[p])
                rows.append([round(scale*v) for v in row])
            # Floating point only suggests a left inverse. Check the row
            # sums of I - W A in integers for all allowed entry errors.
            cols = tuple(zip(*rows))
            for j, inverse in enumerate(duals(cols)):
                w = [round(scale**2*v) for v in inverse]
                error = sum(abs((j == k)*scale**2-sum(a*b for a, b in zip(w, col)))
                            for k, col in enumerate(cols))
                self.assertLess(error + 20*sum(map(abs, w)), scale**2)

    def test_report_preserves_all_errors(self):
        for plan, cents in [(r.STARTS, 0), (r.EXAMPLE, 1)]:
            old = sound(plan, cents)
            bank = {h: sound(plan, cents, h) for h in r.NOTES}
            # A mixture outside the catalogue, so every residual matters.
            y = combine(old + bank[r.NOTES[3]] + bank[r.NOTES[8]], (1, -.8, .3, .4, .09, -.1))
            reader = r.Reader(plan, cents)
            report = reader.measure(y)
            self.assertEqual(len(report.signed), 18)
            errors = reader.errors(report)
            for h in (None, *r.NOTES):
                cols = old+bank.get(h, ())
                raw = norm(residual(y, cols, duals(cols)))/sqrt(len(y))
                self.assertAlmostEqual(errors[h], raw, places=10)

    def test_dimension_and_missing_corner(self):
        for cents in (0, 1):
            for plan in (r.STARTS, r.EXAMPLE):
                cols = r.columns(plan, cents)
                for j in range(2, len(cols), 8):
                    for k in (j, j+1):
                        diff = combine(cols[k:k+7:2], (1, -1, -1, 1))
                        self.assertLess(norm(diff), 1e-12)
                # Thin QR refuses a rank loss even after reorthogonalization.
                basis = r.columns(plan, cents, r.KEEP)
                inverse = duals(basis)
                self.assertEqual(len(inverse), 20)
                for j, row in enumerate(inverse):
                    self.assertAlmostEqual(dot(row, basis[j]), 1)

    def test_duration_before_either_boundary(self):
        held, up = (0, 30, 180), (170, 60, 210)
        for extra in [(), (0,), (90,), (120,), (210,)]:
            errors = r.disputed(r.EXAMPLE + extra)
            fits = {h for h, e in errors.items() if e <= .11}
            self.assertEqual(fits, {held} if extra in [(0,), (210,)] else {held, up})
            self.assertEqual({b-a for _, a, b in fits}, {150})
        self.assertAlmostEqual(min(e for h, e in r.disputed().items() if h not in (held, up)),
                               .1552121854)

    def test_silence_and_indistinguishable_intervals(self):
        plan = (0, 30, 180, 210)  # nothing of the shortest note is sampled
        reader = r.Reader(plan)
        self.assertEqual(reader.limits()[0][0], 0)
        c, _ = sound(plan, 1)
        self.assertLess(max(reader.errors(reader.measure(c)).values()), 1e-8)
        with self.assertRaises(ValueError):
            reader.measure(c[:-1])
        with self.assertRaises(ValueError):
            r.Reader((30, 30))

    def test_continuous_pitch_allowance(self):
        reader = r.Reader(r.EXAMPLE)
        y = r.observations()
        bounds = reader.clearance(reader.measure(y), .11)
        onset, stop = 30, 210
        key = (0, onset, stop)
        self.assertAlmostEqual(min(b for h, b in bounds.items() if h.stop-h.onset != 150),
                               .20430357)
        # Independent projection onto the old sound in the sample domain.
        old = sound(r.EXAMPLE, 1)
        inverse = duals(old)
        v = residual(y, old, inverse)
        radius = norm(v)/sqrt(len(y))
        for h, bound in bounds.items():
            if h.stop-h.onset == 150:
                continue
            c, s = sound(r.EXAMPLE, 1, h)
            u, w = (residual(z, old, inverse) for z in (c, s))
            angle = atan2(-2*dot(u, w), dot(w, w)-dot(u, u))/2
            gain = norm(combine((u, w), (cos(angle), sin(angle))))/sqrt(len(y))
            a = [x*x+z*z for x, z in zip(c, s)]
            times = r.times(r.EXAMPLE)
            variance = dot(a, [t*t for t in times])-dot(a, times)**2/sum(a)
            cost = tau*sqrt(variance/len(y))
            miss = norm(residual(v, (u, w), duals((u, w))))/norm(v)
            self.assertAlmostEqual(bound, gain/cost*sin(asin(miss)-asin(.11/radius)), places=9)
        self.assertAlmostEqual(bounds[key], .20430357)

        # Integrate the actual half cosine through the missing samples.
        def hz(t):
            ramp = min(1, max(0, (t-.140)/.010))
            return r.D6*2**(1/1200)+2-3*cos(pi*ramp)

        cycles = -.12*r.D6*2**(1/1200)
        note = []
        for i in range(5760):
            t = i/24000
            if 30*(i//720) in r.EXAMPLE:
                q = tau*r.D6*(t-.12)
                low = 1.1371*cos(q)+.3102*sin(q)
                high = .2344*cos(tau*cycles)-.4929*sin(tau*cycles)
                window = min(1, (i-720)/120, (5040-i)/120)
                note.append(exp(-t)*(low+window*high))
            cycles += (hz(t)+hz((i+1)/24000))/48000
        self.assertLess(max(abs(a-b) for a, b in zip(note, r.longer_note())), 1e-9)
        self.assertAlmostEqual(norm(combine((y, note), (1, -1)))/sqrt(len(y)), .10646944)

    def test_shared_reports_at_the_threshold(self):
        # Project the note directly onto the four rival columns. Find the
        # worst phase from the angle that diagonalises the 2 by 2 Gram.
        for plan in (r.EXAMPLE, (0, 60, 90, 150), (0, 30, 60, 180)):
            for cents in (0, 1):
                reader = r.Reader(plan, cents)
                for bound, h, k in reader.limits():
                    bank = sound(plan, cents) + sound(plan, cents, k)
                    inverse = duals(bank)
                    c, s = sound(plan, cents, h)
                    u, v = (residual(w, bank, inverse) for w in (c, s))
                    angle = atan2(-2*dot(u, v), dot(v, v)-dot(u, u))/2
                    note = combine((c, s), (cos(angle), sin(angle)))
                    error = residual(note, bank, inverse)
                    self.assertAlmostEqual(norm(error)/sqrt(len(note)), 2*bound, places=10)
                    middle = combine((note, error), (1, -.5))
                    errors = reader.errors(reader.measure(middle))
                    self.assertLessEqual(errors[h], bound+1e-10)
                    self.assertAlmostEqual(errors[k], bound, places=10)

    def test_each_window_plan_and_player(self):
        data = Path(r.__file__).with_name('ringing_scores.js').read_text()
        tables = json.loads(data.split('const ringingScores = ')[1].strip().rstrip(';'))
        for cents in (0, 1):
            plans = r.survey(cents)
            self.assertEqual(set(plans), set(combinations(r.STARTS, 4)))
            pitch = max(plans, key=lambda p: plans[p][0][0])
            timing = max(plans, key=lambda p: plans[p][1][0])
            self.assertEqual(pitch, (0, 60, 90, 150))
            self.assertEqual(timing, (0, 30, 60, 180))
            best = max(plans, key=lambda p: min(plans[p])[0])
            self.assertEqual(best, r.EXAMPLE if cents else timing)
            self.assertAlmostEqual(min(plans[best])[0], .06729799 if cents else .05621240)
            self.assertEqual(sum(min(pair)[0] > .065 for pair in plans.values()), cents)
            self.assertEqual(len(tables[str(cents)]), 70)
            for plan, x, y, h, k, a, b in tables[str(cents)]:
                p, t = plans[tuple(plan)]
                self.assertAlmostEqual(x, p[0], places=7)
                self.assertAlmostEqual(y, t[0], places=7)
                reader = r.Reader(plan, cents)
                self.assertNotEqual(h[0], k[0])
                self.assertNotEqual(a[1:], b[1:])
                self.assertAlmostEqual(reader.limit(r.Note(*h), r.Note(*k)), x, places=7)
                self.assertAlmostEqual(reader.limit(r.Note(*a), r.Note(*b)), y, places=7)


if __name__ == '__main__':
    unittest.main()

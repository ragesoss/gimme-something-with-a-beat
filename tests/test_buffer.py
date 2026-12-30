# SPDX-License-Identifier: GPL-3.0-only
"""Compare the bounded calculations, the stored tail and the one-pass listener."""
from math import cos, dist, hypot, pi, sin, sqrt
from random import Random
import unittest

import buffer as m
import buffer_bounds as proof
from dominance import combine, dot, duals
import reread as rr
import ringing as r


class Buffer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.listener = m.Listener()
        cls.reader = r.Reader(r.EXAMPLE)
        cls.pair = cls.listener.pair()
        cls.old = cls.listener.columns[:2]
        cls.rival = [*cls.old, *rr.smooth_pair(2)]
        cls.inverse = duals(cls.rival)
        cls.dual = rr.basis()[1]

    def test_interval_check(self):
        count, slack, yes, no, live = proof.check()
        self.assertEqual((count, len(proof.MENU)), (23, 48))
        for b in (slack, live):
            self.assertLess(b.hi/proof.SCALE, 2*m.LIMIT*m.MARGIN)
        self.assertLess(yes.hi/proof.SCALE, .1099)
        self.assertGreater(no.lo/proof.SCALE, .1101)
        self.assertEqual((m.PILOT, m.TAIL, m.BANK), (proof.PILOT, proof.HISTORY, 16))

    def check_wave(self, y):
        direct = rr.rms(m.off(y, self.rival, self.inverse))
        report, live = self.listener.live(iter(y))
        other = self.reader.measure(y)
        self.assertAlmostEqual(other.energy, report.energy, places=11)
        self.assertLess(dist(other.signed, report.signed), 1e-11)
        stored = self.listener.stored(other, y[-m.TAIL:])
        self.assertAlmostEqual(self.listener.fixed(other, y), direct, places=10)
        for result in (live, stored):
            lo, hi = result.bounds()
            self.assertLessEqual(lo-1e-12, direct)
            self.assertGreaterEqual(hi+1e-12, direct)
            if abs(direct-m.LIMIT) >= m.MARGIN:
                expected = (150,) if direct > m.LIMIT else (150, 180)
                self.assertEqual(result.durations(m.MARGIN), expected)
        return live, direct

    def test_tail_threshold_against_all_48_waveform_fits(self):
        a, d = self.pair
        self.assertEqual(a[-1429:], d[-1429:])
        self.assertNotEqual(a[-1430], d[-1430])
        x, y = map(self.reader.measure, self.pair)
        self.assertLess(dist(x.signed, y.signed), 1e-12)
        self.assertAlmostEqual(x.energy, y.energy, places=12)
        self.assertIsNone(self.listener.stored(x, a[-1430:]).durations())
        self.assertEqual(self.listener.stored(x, a[-1430:]).durations(m.MARGIN), (150, 180))
        self.assertEqual(self.listener.stored(y, d[-1430:]).durations(m.MARGIN), (150,))
        for sound, expected in zip(self.pair, (.109899555896, .110100250627)):
            _, direct = self.check_wave(sound)
            self.assertAlmostEqual(direct, expected, places=11)
            fits = set()
            for key in proof.MENU:
                c, p, start, end = key
                pair = (rr.smooth_pair(c, start, end) if p == 'bend' else
                        r.columns(r.EXAMPLE, c, (r.Note(p, start, end),))[2:])
                cols = [*self.old, *pair]
                for j, row in enumerate(pair):
                    enclosed = proof.column(key, j)
                    self.assertLess(max(abs(a-b/proof.b.T) for a, b in zip(row, enclosed)), 1e-12)
                if rr.rms(m.off(sound, cols, duals(cols))) <= m.LIMIT:
                    fits.add(end-start)
            self.assertEqual(fits, {150, 180} if direct < m.LIMIT else {150})

    def test_stream_boundaries_and_old_phase(self):
        rng = Random(848)
        noise = [rng.gauss(0., 1.) for _ in range(m.N)]
        free = m.unit(m.off(noise, self.listener.columns, self.dual))
        choices = set()
        for j in range(m.BANK):
            for delta in (0., .5-1e-6, .5, .5+1e-6):
                phase = pi*(j+delta)/m.BANK
                d = cos(phase), sin(phase)
                direction = m.unit(combine(self.listener.T, d))
                hidden = m.unit(combine((direction, free), (rng.uniform(-2, 2), 1.)))
                y = combine((*self.old, *self.listener.H, hidden),
                            (rng.uniform(-2, 2), rng.uniform(-2, 2),
                             m.SIZE*d[0], m.SIZE*d[1], m.RADIUS))
                live, _ = self.check_wave(y)
                choices.add(live.choice)
                self.assertLess(live.width, 2*m.LIMIT*m.MARGIN)
                if delta != .5:
                    self.assertEqual(live.choice, (j+(delta > .5)) % m.BANK)
        self.assertEqual(choices, set(range(m.BANK)))

    def test_fixed_blind_directions(self):
        for weight in [*self.listener.T, *self.listener.U, *self.listener.weights(m.PILOT).lost]:
            x, y = [r.dot(weight, col) for col in self.listener.T]
            d = (-y/hypot(x, y), x/hypot(x, y))
            h = combine(self.listener.H, d)
            v = m.unit(combine(self.listener.T, d))
            first, second = [combine((h, v), (m.SIZE, sign*m.RADIUS)) for sign in (1, -1)]
            self.assertAlmostEqual(r.dot(first, weight), r.dot(second, weight), places=12)
            self.assertLess(self.check_wave(first)[1], m.LIMIT-m.MARGIN)
            self.assertGreater(self.check_wave(second)[1], m.LIMIT+m.MARGIN)

    def test_declines_other_families(self):
        for data in ([], self.pair[0][:-1], self.pair[1]+(0.,), r.observations()):
            with self.assertRaises(ValueError):
                self.listener.live(iter(data))
        with self.assertRaises(ValueError):
            self.listener.stored(self.reader.measure(self.pair[0]), self.pair[0][-1429:])


if __name__ == '__main__':
    unittest.main()

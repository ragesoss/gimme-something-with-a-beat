# SPDX-License-Identifier: GPL-3.0-only
"""Independent checks of the six examples and the two beat puzzles."""

import cmath
from fractions import Fraction as Q
from itertools import permutations
import math

import re
import struct
import unittest
import wave
from xml.etree import ElementTree

import examples as e
import phrase
import render


class BeatTests(unittest.TestCase):
    def test_both_grids(self):
        times = {Q(s, render.RATE) for s in render.QUESTION}
        straight = {Q(i, 3) for i in range(6)}
        swing = {Q(i, 2) + off for i in range(4) for off in [0, Q(1, 3)]}
        self.assertEqual(times, straight & swing)
        self.assertEqual(Q(7, 12) - Q(1, 2), Q(2, 3) - Q(7, 12))

    def test_unchanged_melody(self):
        a, b = [list(phrase.melody(s)) for s in [False, True]]
        self.assertEqual(len(a), 27)
        self.assertEqual([n[0] for n in a], [n[0] for n in b])
        self.assertEqual(sum(x[1] != y[1] for x, y in zip(a, b)), 12)

    def test_beating_and_repeating(self):
        block = render.pulse()
        a = block + [-v for v in block]
        b = block*2
        for k, (v, w) in enumerate(zip(a, b)):
            t = math.tau*k/render.RATE
            self.assertLessEqual(abs(v - 5000*(math.sin(441*t)-math.sin(439*t))), 0.501)
            self.assertEqual(v*v, w*w)
        lag = len(block)
        corr = lambda x: sum(u*v for u, v in zip(x, x[lag:]))
        self.assertLess(corr(a), 0)
        self.assertEqual(corr(a), -corr(b))


class InferenceTests(unittest.TestCase):
    def test_unordered_observations(self):
        for h in (3, 5, 7):
            self.assertEqual(e.partials(h), e.partials(h, -1))
        self.assertLess(e.partials(1)[1], 440)
        self.assertGreater(e.partials(1, -1)[1], 440)
        for h in (2, 4, 6, 8, 13):
            self.assertNotEqual(e.partials(h), e.partials(h, -1))
            for sign in (1, -1):
                orders = [3, 5, 7, h]
                rows = [tuple(sorted(sign*d for d in e.offsets(i))) for i in orders]
                for row in permutations(rows[-1]):
                    result = e.recover_first(orders, rows[:-1] + [row])
                    self.assertEqual(result, (0, -189, -540*sign))

    def test_bridge(self):
        for (u, v, g), w in zip(e.PAIRS, (1, 0.8)):
            self.assertEqual(u + v + 2*g, 0)
            self.assertEqual((u+g)*(v+g) - g*g, -25)
            low, high, share = e.modes(u, v, g)
            self.assertEqual([math.sqrt(193601+176*x) for x in (low, high)], [439, 441])
            self.assertAlmostEqual(share, w)
            self.assertAlmostEqual((high-low)*(share-0.5), g)

    def test_fitted_tones(self):
        for length, expected in ((48000, 0.59471527), (4800, 0.00819766)):
            phasors = [cmath.exp(2j*math.pi*0.25*k/24000) for k in range(length)]
            b = (sum(phasors)/length).conjugate()
            direct = sum(abs(1-b*x)**2 for x in phasors)/length
            self.assertAlmostEqual(direct, expected, places=7)
            self.assertAlmostEqual(direct, e.remaining(0.25, length, 24000))
        self.assertEqual(e.remaining(24000, 48, 24000), 0)

    def test_drift(self):
        def result(rho):
            return e.bounds(e.interval_tracks(rho), "D2", "A4")
        self.assertEqual(result(0), (Q(8, 5), Q(12, 5)))
        self.assertGreater(result(Q(699, 1000))[0], Q(1, 5))
        self.assertEqual(result(Q(7, 10))[0], Q(1, 5))
        extra = [("D2", "A4", Q(6, 5), Q(7, 5))]
        with self.assertRaises(ValueError):
            e.bounds(e.interval_tracks()+extra, "D2", "A4")
        self.assertEqual(e.bounds([], "i", "j"), (-math.inf, math.inf))

    def test_shared_tuning(self):
        for ab, bc, n in ((False, False, 4), (True, False, 3), (False, True, 2)):
            fits = list(e.album(ab, bc))
            self.assertEqual(len(fits), n)
            self.assertEqual({key for tuning, key in fits}, {"B", "C"})
        self.assertEqual(list(e.album()), [((-1, 1, -1), "B")])
        unanchored = [t for t, key in e.album(anchor=False)]
        self.assertEqual(set(unanchored), {(-1, 1, -1), (1, -1, 1)})

    def test_experimental_design(self):
        self.assertEqual(e.design(e.PROBES["bass"]), (4, 2, 2))
        self.assertEqual(e.design(e.PROBES["C alone"]), (2, 1, 1))
        self.assertEqual(e.design(e.PROBES["both"]), (1, 0, 2))


class PublicationTests(unittest.TestCase):
    def test_listening_examples(self):
        root = render.ROOT
        files = set((root/"audio").glob("*.wav"))
        page = (root/"listen.html").read_text(encoding="utf-8")
        self.assertEqual(len(files), 29)
        self.assertNotIn("autoplay", page)
        self.assertEqual(files, {root/f for f in re.findall(r'src="(audio/[^"]+)"', page)})
        for name, expected in render.clips():
            path = root/"audio"/(name+".wav")
            files.remove(path)
            with wave.open(str(path), "rb") as audio:
                self.assertEqual(audio.getparams()[:4], (1, 2, render.RATE, len(expected)))
                data = audio.readframes(len(expected))
            heard = struct.unpack(f"<{len(expected)}h", data)
            self.assertTrue(0 < max(map(abs, heard)) < 32767)
            self.assertLessEqual(max(abs(x-y) for x, y in zip(heard, expected)), 1, name)
        self.assertFalse(files)

    def test_figures(self):
        for stem, source in (("strings", render.figure), ("beats", render.beats_figure),
                             ("timing", render.timing_figure), ("drift", render.drift_figure),
                             ("overlap", render.overlap_figure), ("contact", render.contact_figure),
                             ("phase", render.phase_figure), ("detuning", render.detuning_figure),
                             ("joint-press", render.press_figure),
                             ("duration", render.duration_figure), ("bridge", render.bridge_figure)):
            svg = (render.ROOT/"figures"/(stem+".svg")).read_text(encoding="utf-8")
            ElementTree.fromstring(svg)
            self.assertEqual(svg, "\n".join(source()) + "\n")

    def test_local_links(self):
        for path in render.ROOT.rglob("*.md"):
            for href in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding="utf-8")):
                if "://" not in href:
                    self.assertTrue((path.parent/href.partition("#")[0]).is_file(), (path, href))


if __name__ == "__main__":
    unittest.main()

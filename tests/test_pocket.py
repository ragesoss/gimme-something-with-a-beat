# SPDX-License-Identifier: GPL-3.0-only
"""Study 0h. Check the scores without installing either sibling music engine."""
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import unittest

import rhythm

ROOT = Path(__file__).resolve().parents[1]
SCORES = json.loads((ROOT/"pocket_scores.js").read_text().split("const POCKET_SCORES = ")[1]
                    .split(";\nif (")[0])
# Observed attacks, reference part, example tally, memory without / with
# identification, and the two memory lengths with the extra live voice.
CASES = {
    "bluegrass": (("x.x.x.xxx.xxxxxx", "x.x.x.xxxxxxx.xx"), "x...x...x...x...",
                  "x??xxxx", [10, 6], [12, 7, 12, 6]),
    "dobro": (rhythm.change_pair(12), "x.xxxxxxxx.x", "x???xxx", [4, 8], [10, 6, 7, 5]),
    "bossa": (("x..x..x.x.x..x.x", "x.x..x.x..x..x.x"), "x..x..x...x..x..",
              "xxxx", [6, 8], [10, 8, 10, 8]),
    "seven": (("xxxx.xx", "x.xxxxx"), "x..xx..", "xxxx", [4, 4], [6, 6, 4, 4]),
}


def bits(s):
    return sum((c == "x") << i for i, c in enumerate(s))


def pulse_word(n, times):
    return "".join("x" if i in times else "." for i in range(n))


def counts(word, offsets):
    return rhythm.parity_count(bits(word), len(word), offsets)


def history(words, guide=""):
    """First sufficient length, by explicit complete passages starting at each i."""
    n = len(words[0])
    for k in range(n+1):
        endings = defaultdict(set)
        for w in words:
            for i in range(n):
                endings[(w*2)[i:i+k], (guide*2)[i:i+k]].add((w*2)[i+k])
        if all(len(v) == 1 for v in endings.values()):
            return k


class PocketTests(unittest.TestCase):
    def test_from_events(self):
        self.assertEqual(CASES.keys(), SCORES.keys())
        for key, (words, guide, _, _, _) in CASES.items():
            s = SCORES[key]
            n = s["n"]
            for hand, w in zip("ab", words):
                self.assertEqual(pulse_word(n, {e["at"] for e in s[hand]}), w)
            instrument = dict(bluegrass="bass", bossa="rim", seven="kick").get(key)
            times = s.get("arrivals") or {e["at"] for e in s["band"] if e["voice"] == instrument}
            self.assertEqual(pulse_word(n, times), guide)
            for layer in ("a", "b", "band"):
                for e in s[layer]:
                    self.assertTrue(0 <= e["at"] < n)
                    self.assertTrue(e["seconds"] > 0 and e["gain"] > 0)
                    self.assertLess(abs(e["ms"]), 15000/s["bpm"])
        for hand in "ab":
            events = SCORES["bluegrass"][hand]
            self.assertEqual(len(events), 31)
            self.assertEqual({e["at"] for e in events if e["role"] != "up"}, set(range(0, 16, 2)))
            # Follow the pitch at each destination, carrying it across every unpicked slide.
            s = SCORES["dobro"]
            path = {e["at"]: e["midi"] for e in s[hand]}
            for e in s[hand]:
                for t, m in e["path"]:
                    at = e["at"] + t*s["bpm"]/30
                    if abs(round(at)-at) < 1e-4:
                        path[round(at)] = m
            self.assertEqual(sorted(path), s["arrivals"])
            self.assertEqual([path[i] for i in sorted(path)], [67,69,71,72,71,69,66,67,69,66])
        self.assertEqual({e["at"] for e in SCORES["bossa"]["band"] if e["voice"]=="brush"},
                         set(range(16)))

    def test_tallies_and_waits(self):
        for key, (words, guide, mask, example, memory) in CASES.items():
            n = len(words[0])
            selected = tuple(i for i, c in enumerate(mask) if c == "x")
            self.assertEqual([counts(w, selected) for w in words], example)
            splits = [shape for k in range(1, n+1) for shape in rhythm.intervals(k)
                      if counts(words[0], shape) != counts(words[1], shape)]
            if key == "seven":
                self.assertFalse(splits)
                self.assertIn(words[0], words[1]*2)
                self.assertEqual([(bits(guide) & bits(w)).bit_count() for w in words], [2, 3])
            else:
                self.assertEqual(splits[0][-1]+1, len(mask))
                self.assertEqual(any(len(s) == s[-1]+1 for s in splits), key == "bossa")
            self.assertEqual([history(words), max(map(rhythm.memory, words)), history(words, guide),
                              max(history([w], guide) for w in words)], memory)

    def test_one_mistake(self):
        # With the downbeat unknown, even a perfect binary transcription with
        # one extra or missed attack cannot guarantee separation at distance 2.
        for key, distance in zip(("bluegrass", "dobro", "bossa", "seven"), (2, 2, 4, 0)):
            a, b = CASES[key][0]
            self.assertEqual(min((bits(a)^bits(b[i:]+b[:i])).bit_count()
                                 for i in range(len(b))), distance)
        a, b = [bits(w) for w in CASES["bossa"][0]]
        errors = [0]+[1 << i for i in range(16)]
        ties = {}
        unresolved = {(i, j) for i in range(17) for j in range(17)}
        for width, left in enumerate([131, 75, 50, 9, 1, 0], 1):
            for shape in rhythm.intervals(width):
                x, y = [[rhythm.parity_count(w^e, 16, shape) for e in errors] for w in (a, b)]
                ties[shape] = {(i, j) for i, u in enumerate(x) for j, v in enumerate(y) if u == v}
                unresolved &= ties[shape]
            self.assertEqual(len(unresolved), left)
            if width == 5:
                self.assertEqual(unresolved, {(6, 10)})
        self.assertTrue(all(x & y for x, y in combinations(ties.values(), 2)))
        self.assertFalse(ties[0,1,2,3] & ties[0,4] & ties[0,2,3,4,5])

    @unittest.skipUnless(shutil.which("node"), "optional browser arithmetic and audio check needs Node")
    def test_player(self):
        run = subprocess.run(["node", "tests/pocket.cjs"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        results = json.loads(run.stdout)
        for key, (words, guide, mask, _, memory) in CASES.items():
            browser = results[key]
            self.assertEqual(browser["words"], list(words))
            self.assertEqual(browser["guide"], guide)
            self.assertEqual(browser["memory"], memory)
            self.assertEqual(browser["example"], mask)
            expected = [[counts(w, shape) for w in words]
                        for k in range(1, len(guide)+1) for shape in rhythm.intervals(k)]
            self.assertEqual(browser["counts"], expected)


if __name__ == "__main__":
    unittest.main()

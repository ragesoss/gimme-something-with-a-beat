# SPDX-License-Identifier: GPL-3.0-only
"""Study 0g. Read the attack words directly, independently of the census."""
from collections import Counter
from itertools import combinations, product
import unittest

from research import rhythm_widths
import rhythm


def windows(loop, width):
    return Counter((loop + loop)[i:i+width] for i in range(len(loop)))


def tally(loop, selected):
    return sum(sum(loop[(i+j) % len(loop)] == "x" for j in selected) % 2
               for i in range(len(loop)))


def hidden(n, *ends):
    """All four cyclic gaps would have to fit below the visibility threshold."""
    corners = sorted({t % n for t in ends})
    if len(corners) < 4:
        return False
    return max(v-u for u, v in zip(corners, corners[1:] + [corners[0]+n])) <= (n+2)//3


class HalvesTests(unittest.TestCase):
    def test_tight_examples(self):
        for n in range(6, 121, 2):
            e, f = rhythm.change_pair(n)
            self.assertEqual(len(e), n)
            self.assertEqual(e.count("x") % 2, 0)
            self.assertNotIn(f, e + e)
            width = 2*n//3 - 1
            self.assertEqual(windows(e, width-1), windows(f, width-1))
            if n == 6:
                self.assertEqual([tally(s, range(3)) for s in (e, f)], [4, 6])
                continue
            self.assertIn(f, (e + e)[::-1])
            short = n//3 - 1
            middle = width - short
            extra = next(i for i in range(1, width) if i not in (short, middle))
            b, c = sorted((middle, extra))
            selection = (*range(b), *range(c, width))
            self.assertEqual(tally(f, selection) - tally(e, selection), 4)

    def test_halves_for_both_hit_parities(self):
        for n in range(6, 13, 2):
            for word in product((0, 1), repeat=n):
                h = n//2
                signs = [(-1)**sum((word + word)[i:i+h]) for i in range(n)]
                self.assertEqual(signs[h:], [(-1)**sum(word) * v for v in signs[:h]])

    def test_example_and_live_history(self):
        e, f = rhythm.change_pair(12)
        self.assertEqual((e, f), ("x.xx..xx...x", "x...xx..xx.x"))
        self.assertEqual([tally(s, (0, 4, 5)) for s in (e, f)], [6, 6])
        self.assertEqual([tally(s, (0, 4, 5, 6)) for s in (e, f)], [4, 8])
        self.assertEqual([rhythm.memory(s) for s in (e, f)], [6, 6])
        for recent in ("x.xx..", "..xx.xx.."):
            self.assertEqual([rhythm.continuations(s, len(recent))[recent] for s in (e, f)],
                             [{"x"}, {"."}])
        self.assertFalse(set(windows(e, 10)) & set(windows(f, 10)))

    def test_neighbour_and_half_rows(self):
        for n in range(6, 121, 2):
            b, h = (n+2)//3, n//2
            a = n - 2*b
            for q in range(1, h+1):
                near = {r for r in range(n) if hidden(n, 0, 1, r, r+q)}
                if q > b:
                    self.assertFalse(near)
                    continue
                half = {r for r in range(h) if hidden(n, 0, h, r, r+q)}
                self.assertTrue(near <= set(range(n-b-q, b+2)))
                self.assertTrue(half <= set(range(n-b-q, b+1)))
                if q < a:
                    self.assertLessEqual(len(near), 1)
                if q == a:
                    self.assertLessEqual(len(near), 2)
                    self.assertLessEqual(len(half), 1)

    def test_regrouping_the_four_ends(self):
        for n in range(6, 121, 2):
            b, h = (n+2)//3, n//2
            a = n - 2*b

            def possible(j, q, allowed):
                def active(u, v):
                    return min(abs(v-u), n-abs(v-u)) in allowed
                for r in range(n-q):
                    if not hidden(n, 0, j, r, r+q):
                        continue
                    if ((active(0, r) or active(j, r+q)) and
                            (active(0, r+q) or active(j, r))):
                        yield r

            if b-a == 2:
                self.assertTrue(set(possible(1, b, {b-1, b})) <= {b-1, b})
                self.assertTrue({r % h for r in possible(h, b, {b-1, b})} <= {b-1})
            for q in range(a+1, b+1):
                self.assertEqual(list(possible(1, q, {q})), [])

    def test_minimum_gap(self):
        for n in range(8, 51, 2):
            b = (n+2)//3
            for r, t, u in combinations(range(1, n), 3):
                gaps = r, t-r, u-t, n-u
                if max(gaps) > b:
                    continue
                p = min(gaps)
                if p < 2:
                    continue
                # Rotate the minimum gap to the first position.
                if p == r:
                    q = u-t
                    self.assertLessEqual(n-b-q, t)
                    self.assertLessEqual(t, p+b)
                    self.assertLessEqual(p+q+2*b-n+1, p+3)

    def test_independent_counts(self):
        # Count using complete strings and runs of selected positions.
        for n in range(6, 13, 2):
            words = set()
            for bits in product(".x", repeat=n):
                if bits.count("x") % 2:
                    continue
                s = "".join(bits)
                words.add(min(s[i:] + s[:i] for i in range(n)))
            self.assertEqual(rhythm_widths.rotation_count(n, even_hits=True), len(words))
            k = 2*n//3 - 1
            report = {s: [] for s in words}
            for w in range(1, k+1):
                for mask in product("01", repeat=w):
                    chosen = "".join(mask)
                    if chosen.strip("0") != chosen or chosen.count("01") > 1:
                        continue
                    shape = [i for i, c in enumerate(chosen) if c == "1"]
                    for s in words:
                        report[s].append(tally(s, shape))
                counts = Counter(map(tuple, report.values()))
                if w == k-1:
                    pairs = sum(a*(a-1)//2 for a in counts.values())
                    self.assertGreater(pairs, 0)
            self.assertEqual(len(counts), len(words))
            self.assertEqual(rhythm_widths.switch_census(n), (pairs, k))


if __name__ == "__main__":
    unittest.main()

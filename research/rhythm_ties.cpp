// SPDX-License-Identifier: GPL-3.0-only
// Optional fast path for rhythm_widths.py. Report ties through order 3 or,
// with --switches, ties one pulse short of the proposed even-hit width.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <iostream>
#include <string>
#include <utility>
#include <vector>

using Word = std::uint32_t;
using Wide = std::uint64_t;
using Row = std::pair<Wide, Word>;

struct Census {
    int n;
    bool switches;
    std::vector<std::vector<Row>> by_hits;

    Census(int length, bool parity) : n(length), switches(parity), by_hits(n / 2 + 1) {}

    Word shift(Word x, int i) const {
        // Only bits under the original word are inspected by the counts.
        return Word(((Wide(x) << n) | x) >> i);
    }

    Wide prefix(Word x) const {
        // Twelve exact five-bit counts. This only groups candidates for comparison.
        Wide key = 0;
        for (int j = 1; j <= 8; ++j)
            key = (key << 5) | std::popcount(x & shift(x, j));
        Word adjacent = x & shift(x, 1);
        for (int j = 2; j <= 5; ++j)
            key = (key << 5) | std::popcount(adjacent & shift(x, j));
        return key;
    }

    Word rotate(Word x, int i) const {
        return shift(x, i) & (UINT32_MAX >> (32 - n));
    }

    Wide switch_prefix(Word x) const {
        // Try lengths up to nine, with and without skipping pulse 2.
        // Each tally is even since each hit occurs in equally many
        // selections. Fifteen base-17 digits fit in 64 bits.
        Word run = x, second = rotate(x, 1);
        Wide key = 0;
        for (int c = 2; c <= std::min(9, 2*n/3 - 2); ++c) {
            run ^= rotate(x, c-1);
            key = key*17 + std::popcount(run) / 2;
            if (c > 2) key = key*17 + std::popcount(run ^ second) / 2;
        }
        return key;
    }

    bool switches_agree(Word x, Word y) const {
        // Bit i of u[j] gives the parity of j pulses starting at i.
        // XOR three such stretches to select [0,a) and [b,c) together.
        Word u[33] = {}, v[33] = {};
        for (int c = 1; c <= 2*n/3 - 2; ++c) {
            u[c] = u[c-1] ^ rotate(x, c-1);
            v[c] = v[c-1] ^ rotate(y, c-1);
            if (std::popcount(u[c]) != std::popcount(v[c])) return false;
            for (int a = 1; a < c; ++a)
                for (int b = a+1; b < c; ++b)
                    if (std::popcount(u[a] ^ u[b] ^ u[c]) !=
                        std::popcount(v[a] ^ v[b] ^ v[c])) return false;
        }
        return true;
    }

    void extend(int i, int period, Word word, int hits) {
        if (hits > n / 2) return;
        if (i == n) {
            if (n % period == 0 && (!switches || hits % 2 == 0))
                by_hits[hits].emplace_back(switches ? switch_prefix(word) : prefix(word), word);
            return;
        }
        // Same necklace recursion as rhythm.py, low bit first.
        bool bit = i >= period && ((word >> (i - period)) & 1);
        extend(i + 1, period, word | (Word(bit) << i), hits + bit);
        if (!bit) extend(i + 1, i + 1, word | (Word(1) << i), hits + 1);
    }

    bool agree(Word x, Word y) const {
        if (switches) return switches_agree(x, y);
        for (int i = 9; i <= n / 2; ++i)
            if (std::popcount(x & shift(x, i)) != std::popcount(y & shift(y, i)))
                return false;
        for (int i = 1; i < n; ++i) {
            Word a = x & shift(x, i), b = y & shift(y, i);
            for (int j = i + 1; j < n; ++j)
                if (std::popcount(a & shift(x, j)) != std::popcount(b & shift(y, j)))
                    return false;
        }
        return true;
    }

    void run() {
        extend(0, 1, 0, 0);
        Wide total = 0;
        for (int hits = 0; hits <= n / 2; ++hits) {
            auto& rows = by_hits[hits];
            total += rows.size() * (2 * hits == n ? 1 : 2);
            std::sort(rows.begin(), rows.end());
            for (auto i = rows.begin(); i != rows.end(); ++i) {
                for (auto j = i + 1; j != rows.end() && j->first == i->first; ++j)
                    if (agree(i->second, j->second))
                        std::cout << i->second << ' ' << j->second << '\n';
            }
        }
        std::cout << "total " << total << '\n';
    }
};

int main(int argc, char** argv) {
    bool switches = argc == 3 && std::string(argv[2]) == "--switches";
    int n = argc == 2 || switches ? std::stoi(argv[1]) : 0;
    if (n < 12 || n > 32 || n % 2) {
        std::cerr << "Choose an even number from 12 through 32.\n";
        return 1;
    }
    Census(n, switches).run();
}

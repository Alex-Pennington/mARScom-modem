// SPDX-License-Identifier: GPL-3.0-or-later
// Offline rank audit of already recorded K=7 branch observations.
// Compile separately. Nothing here is linked into the receiver.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {
using Score = __int128;
using Word = std::uint64_t;
constexpr int states = 64, cap = 256;
constexpr Score unreachable = -(Score(1) << 125);

// Each input was scaled by one common power of two. Bound the largest
// sum by 80 * 2^115, well below both the sentinel and signed overflow.
Score read_score() {
    std::string s;
    if (!(std::cin >> s)) throw std::runtime_error("missing score");
    bool negative = s[0] == '-';
    if (s.size() <= size_t(negative)) throw std::runtime_error("empty score");
    Score x = 0;
    for (size_t i = negative; i < s.size(); ++i) {
        if (s[i] < '0' || s[i] > '9') throw std::runtime_error("bad digit");
        x = 10*x + (s[i]-'0');
        if (x >= (Score(1)<<115)) throw std::runtime_error("score range");
    }
    return negative ? -x : x;
}

struct Audit {
    int n, better = 0, equal = 0;
    Score branch[40][states*2];
    Score suffix[41][states];
    Score target;

    explicit Audit(int length) : n(length) {
        for (int i = 0; i < n; ++i) {
            const Score a = read_score(), b = read_score();
            for (int r = 0; r < 128; ++r)
                branch[i][r] = (__builtin_parity(r & 0x6d) ? -a : a)
                             + (__builtin_parity(r & 0x4f) ? -b : b);
        }
    }

    Score metric(Word emitted) const {
        // The first six transmitted bits are the closing state.
        int start = emitted >> (n-6), q = start;
        Score sum = 0;
        for (int i = 0; i < n; ++i) {
            int bit = (emitted >> (n-1-(i+6)%n)) & 1;
            int r = q*2 + bit;
            sum += branch[i][r];
            q = r & 63;
        }
        if (q != start) throw std::runtime_error("rotation");
        return sum;
    }

    void visit(int i, int q, Score prefix) {
        Score bound = prefix + suffix[i][q];
        if (better >= cap || bound < target || (bound == target && equal > cap)) return;
        if (i == n) {
            if (prefix > target) ++better;
            else if (equal <= cap) ++equal;
            return;
        }
        for (int r : {2*q, 2*q+1})
            visit(i+1, r & 63, prefix + branch[i][r]);
    }

    void audit(Word truth, Word native) {
        target = metric(truth);
        Score best = unreachable;
        for (int start = 0; start < states; ++start) {
            std::fill_n(suffix[n], states, unreachable);
            suffix[n][start] = 0;
            for (int i = n-1; i >= 0; --i) {
                for (int q = 0; q < states; ++q) {
                    int r = 2*q;
                    suffix[i][q] = std::max(branch[i][r]+suffix[i+1][r & 63],
                                            branch[i][r+1]+suffix[i+1][(r+1) & 63]);
                }
            }
            best = std::max(best, suffix[0][start]);
            if (better < cap) visit(0, start, 0);
        }
        if (metric(native) != best || (better < cap && !equal))
            throw std::runtime_error("native winner or closed-path count mismatch");
        // Once saturated, the tie count may be incomplete.
        std::cout << better << ' ' << (better == cap ? -1 : equal) << '\n';
    }
};
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int n;
    Word truth, native;
    while (std::cin >> n) {
        if (n < 6 || n > 40 || !(std::cin >> truth >> native) ||
            (truth >> n) || (native >> n)) return 2;
        Audit(n).audit(truth, native);
    }
    return std::cin.eof() ? 0 : 2;
}

// SPDX-License-Identifier: GPL-3.0-or-later
// Offline word metric check. No acquisition, end detection or delivery.
#include "m110d/appd_rx.h"
#include <cmath>
#include <cstdint>
#include <iostream>

int main() {
    using namespace m110d;
    const auto &ip = *interleaver_params(0, 1);
    const auto &wp = *waveform_params(0);
    if (ip.bits != 80 || ip.input_bits != 40) return 1;
    const auto code = ConvCode::make(false);
    int count;
    if (!(std::cin >> count) || count <= 0 || count > 128) return 2;
    for (int k = 0; k < count; ++k) {
        std::vector<double> block(80), coded(80), s1, s2;
        for (int j = 0; j < 40; ++j) {
            double a, b, c, d;
            if (!(std::cin >> a >> b >> c >> d)) return 3;
            for (double z : {a, b, c, d})
                if (!std::isfinite(z) || z < 0.0 || z > 1.000000000001) return 4;
            block[2*j] = std::max(a, b) - std::max(c, d);
            block[2*j+1] = std::max(a, c) - std::max(b, d);
        }
        for (int j = 0; j < 80; ++j) coded[j] = block[(j*ip.increment) % 80];
        if (!depuncture(coded, 40, wp, s1, s2)) return 5;
        const auto bits = viterbi_tb(s1, s2, code);
        if (bits.size() != 40) return 6;
        std::uint64_t word = 0;
        // Encoded pair j carries payload bit (j+6) mod 40 as the newest bit.
        for (int i = 0; i < 40; ++i) word = (word << 1) | bits[(i+40-6)%40];
        std::cout << word << '\n';
    }
    return (std::cin >> std::ws).eof() ? 0 : 7;
}

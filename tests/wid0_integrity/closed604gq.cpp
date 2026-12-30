// SPDX-License-Identifier: GPL-3.0-or-later
// Feed stored word metrics into the original unmodified closed-path solver.
#include <cmath>
#include <cstdio>
#include "m110d/appd_rx.h"

int main() {
    const auto code = m110d::ConvCode::make(false);
    std::vector<double> a(40), b(40);
    double soft[80];
    while (true) {
        auto n = std::fread(soft, 1, sizeof soft, stdin);
        if (!n && std::feof(stdin)) return 0;
        if (n != sizeof soft) return 1;
        for (int j = 0; j < 40; ++j) {
            a[j] = soft[22*j % 80];
            b[j] = soft[(22*j+11) % 80];
            if (!std::isfinite(a[j]) || !std::isfinite(b[j])) return 2;
        }
        const auto bits = m110d::walsh_closed_path(a, b, code);
        unsigned long long word = 0;
        for (int j = 0; j < 40; ++j) word = (word << 1) | bits[(j+34)%40];
        if (std::printf("%010llx\n", word) < 0) return 3;
    }
}

// SPDX-License-Identifier: GPL-3.0-or-later
// Compile with the generated CW06 test headers.
#include "m110d/appd_rx.h"
#include <iostream>

int main() {
    using namespace m110d;
    for (int n : {256, 512}) {
        std::vector<cplx> x(n);
        for (int i = 0; i < n; i++) x[i] = {std::cos(i*.02), std::sin(i*.34)};
        const auto original = x;
        AppDRx::cw06_fft(x, false);
        for (int j : {0, 1, 7, n-7}) {
            cplx expected{};
            for (int k = 0; k < n; ++k)
                expected += original[k]*std::polar(1., -2*M_PI*k*j/n);
            if (std::abs(expected-x[j]) > 1.e-8) return 1;
        }
        AppDRx::cw06_fft(x, true);
        for (int i = 0; i < n; ++i) if (std::abs(x[i]-original[i]) > 1.e-10) return 2;
        int windows = 0;
        std::vector<cplx> tone(13*n);
        if (AppDRx::cw06_filter(tone, n, n, windows) || windows != 24) return 3;
        for (int i = 0; i < 13*n; ++i) tone[i] = std::polar(1., -2*M_PI*11*i/n);
        const auto before = tone;
        if (AppDRx::cw06_filter(tone, n, n, windows) != windows || windows != 24) return 4;
        if (!std::equal(tone.begin(), tone.begin()+n, before.begin())) return 5;
        double residual = 0;
        for (int i = n; i < 12*n; ++i) residual += std::norm(tone[i]);
        if (residual/(11*n) > .001) return 6;
        std::cout << n << " residual fraction " << residual/(11*n) << "\n";
    }
}

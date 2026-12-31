// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <algorithm>
#include <cmath>
#include <complex>
#include <vector>

namespace cw01 {
using C = std::complex<double>;
constexpr double tau = 6.283185307179586476925286766559;

// Radix-2 DFT of a real capture with at least twofold zero padding.
inline double peak(const std::vector<double>& x, double rate) {
    size_t n = 1;
    while (n < x.size()*2) n *= 2;
    std::vector<C> v(n);
    std::copy(x.begin(), x.end(), v.begin());
    for (size_t i = 1, j = 0; i < n; ++i) {
        size_t bit = n/2;
        while (j & bit) { j ^= bit; bit >>= 1; }
        j |= bit;
        if (j > i) std::swap(v[i], v[j]);
    }
    for (size_t h = 1; h < n; h *= 2) {
        const auto step = std::polar(1., -tau/(2*h));
        for (size_t i = 0; i < n; i += 2*h) {
            C w = 1;
            for (size_t j = i; j < i+h; ++j, w *= step) {
                auto t = v[j+h]*w;
                v[j+h] = v[j]-t;
                v[j] += t;
            }
        }
    }
    size_t best = size_t(std::ceil(300*n/rate));
    for (size_t j = best+1; j <= 2700*n/rate; ++j)
        if (std::norm(v[j]) > std::norm(v[best])) best = j;
    return best*rate/n;
}

// Diagnostic returns the fitted frequency in mHz, or zero on bypass.
// The caller supplies y as a separate copy of x. No signal metadata.
inline int subtract(const std::vector<double>& x, std::vector<double>& y) {
    const double rate = 9600;
    const size_t n = x.size(), mid = n/2;
    if (n < 256 || n != y.size()) return 0;
    double energy[2]{};
    for (size_t i = 0; i < n; ++i) energy[i >= mid] += x[i]*x[i];
    if (!(energy[0] > 0 && energy[1] > 0)) return 0;
    double hz = peak(x, rate);
    // The halves' centers are n/2 samples apart. Their relative phase
    // resolves the residual error within a padded bin.
    for (int round = 0; round < 2; ++round) {
        C z[2]{}, w = 1;
        const C step = std::polar(1., -tau*hz/rate);
        for (size_t i = 0; i < n; ++i, w *= step) z[i >= mid] += w*x[i];
        if (!round) {
            hz += std::arg(z[1]*std::conj(z[0]))*rate/(tau*(n/2.));
            if (!(hz >= 300 && hz <= 2700)) return 0;
            continue;
        }
        const C sum = z[0]+z[1];
        if (2*std::norm(sum) < .15*n*(energy[0]+energy[1]) ||
            2*std::norm(z[0]) < .08*mid*energy[0] ||
            2*std::norm(z[1]) < .08*(n-mid)*energy[1]) return 0;
        w = 2.*sum/double(n);
        for (double& a : y) {
            a -= w.real();
            w *= std::conj(step);
        }
    }
    return int(std::lround(1000*hz));
}
}  // namespace cw01

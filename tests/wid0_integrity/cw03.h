// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include "cw01.h"

namespace cw03 {
using cw01::C;
using cw01::tau;

inline double median(std::vector<double> a) {
    auto m = a.begin() + a.size()/2;
    std::nth_element(a.begin(), m, a.end());
    return *m;
}

// Fit instantaneous frequency = center + span*u for -0.5 <= u <= 0.5.
// Output is signed end-to-end drift in mHz. Zero means no subtraction.
inline int subtract(const std::vector<double>& x, std::vector<double>& y) {
    constexpr size_t windows = 32;
    constexpr double rate = 9600;
    const size_t n = x.size(), mid = n/2;
    if (n < 4096 || n != y.size()) return 0;
    const double seconds = (n-1)/rate;
    auto position = [=](double i) { return i/(n-1)-.5; };
    double energy[2]{}, u[windows], peak[windows];
    for (size_t i = 0; i < n; ++i) energy[i >= mid] += x[i]*x[i];
    if (!(energy[0] > 0 && energy[1] > 0 && std::isfinite(energy[0]+energy[1]))) return 0;

    // Local spectral slopes give the initial track without a sweep bank.
    std::vector<double> slopes, centers;
    for (size_t j = 0; j < windows; ++j) {
        size_t lo = n*j/windows, hi = n*(j+1)/windows;
        u[j] = position(.5*(lo+hi-1));
        peak[j] = cw01::peak(std::vector<double>(x.begin()+lo, x.begin()+hi), rate);
        for (size_t k = 0; k+windows/4 <= j; ++k)
            slopes.push_back((peak[j]-peak[k])/(u[j]-u[k]));
    }
    double span = median(slopes);
    for (size_t j = 0; j < windows; ++j) centers.push_back(peak[j]-span*u[j]);
    double center = median(centers);
    if (std::abs(span) < 20) return 0;
    auto basis = [&](size_t i) {
        const double t = position(i);
        return std::polar(1., tau*seconds*t*(center+.5*span*t));
    };
    // Unwrapped residual phase is quadratic. Fit on the nominal symmetric
    // grid of window centers. Rounding of the actual centers is <1 sample.
    for (int pass = 0; pass < 3; ++pass) {
        double linear = 0, quad = 0, l2 = 0, q2 = 0, phase = 0;
        C prev = 1;
        for (size_t j = 0; j < windows; ++j) {
            C z{};
            for (size_t i = n*j/windows; i < n*(j+1)/windows; ++i)
                z += x[i]*std::conj(basis(i));
            phase += std::arg(z*std::conj(prev));
            prev = z;
            const double t = (j+.5)/windows-.5;
            const double q = t*t-(1.-1./(windows*windows))/12.;
            linear += t*phase;
            quad += q*phase;
            l2 += t*t;
            q2 += q*q;
        }
        center += linear/(l2*tau*seconds);
        span += 2*quad/(q2*tau*seconds);
    }
    const double half = std::abs(span)/2;
    if (!(half >= 10 && center-half >= 300 && center+half <= 2700)) return 0;
    C h[2]{};
    for (size_t i = 0; i < n; ++i) h[i >= mid] += x[i]*std::conj(basis(i));
    const C z = h[0]+h[1];
    if (!(2*std::norm(z) >= .15*n*(energy[0]+energy[1]) &&
          2*std::norm(h[0]) >= .08*mid*energy[0] &&
          2*std::norm(h[1]) >= .08*(n-mid)*energy[1])) return 0;
    const C gain = 2.*z/double(n);
    for (size_t i = 0; i < n; ++i) y[i] -= (gain*basis(i)).real();
    return int(std::lround(1000*span));
}
} // namespace cw03

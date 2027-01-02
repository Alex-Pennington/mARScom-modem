// test_watterson_complex - hfchansim's Watterson model fades with complex taps.
//
// Copyright (C) the pennington_m110a_demod authors.
// Licensed under the GNU General Public License v3.0, the same as this repository's
// LICENSE file. SPDX-License-Identifier: GPL-3.0-only
//
// Issue #1: WattersonChannel multiplied the real signal by abs(tap), which drops the Doppler
// phase of the fading gain: a tone stays a tone, with amplitude modulation only. A complex
// gain g(t) multiplies the analytic signal, so a tone at f comes out as Re{g(t) e^{j2 pi f t}}.
// Demodulating the output against the tone gives back g(t): circular, so the quadrature
// component carries as much power as the in-phase one (abs(tap) leaves none).
//
//   1. one fading path, 1 kHz tone at 8 kHz: mean output power = input power (paths scaled to unit total power)
//      and the quadrature (phase) component has the same power as the in-phase one
//   2. the demodulated gain is not constant (Doppler spread: most of its power is variation
//      about its mean) and its phase wanders by more than 2 rad
//   3. no fading (Doppler 0), two paths: output = (gain1 x[n] + gain2 x[n - delay]) scaled to
//      unit total power
//   4. a 2.8-sample delay is rounded to 3 (E.5.2)
//
// Exit status 1 when a check fails.

#include "channel/watterson.h"

#include <cmath>
#include <cstdio>
#include <vector>

namespace {
int fails = 0;
void check(bool ok, const char* what, double a, double b) {
    std::printf("%s  %s  (%.4f, %.4f)\n", ok ? "pass" : "FAIL", what, a, b);
    if (!ok) fails++;
}
}  // namespace

int main() {
    const int fs = 8000;
    const double f0 = 1000.0, kPi = appe::kPi;
    const size_t n = (size_t)fs * 100;  // 100 s: some 200 correlation times at 2 Hz

    std::vector<float> x(n);
    for (size_t i = 0; i < n; i++) x[i] = (float)std::cos(2 * kPi * f0 * (double)i / fs);

    // ---- 1, 2: one fading path (path 2 at -300 dB) ----
    m110a::WattersonChannel::Config cfg;
    cfg.sample_rate = (float)fs;
    cfg.doppler_spread_hz = 2.0f;
    cfg.delay_ms = 1.0f;
    cfg.path1_gain_db = -3.0f;
    cfg.path2_gain_db = -300.0f;
    cfg.seed = 7;
    m110a::WattersonChannel ch(cfg);
    std::vector<float> y = ch.process(x);

    // Demodulate against the tone's analytic signal: z = y_a / x_a = g * gain (path 2 absent).
    std::vector<double> yd(y.begin(), y.end()), xd(x.begin(), x.end());
    std::vector<appe::cd> ya = appe::analytic(yd), xa = appe::analytic(xd);
    double pin = 0, pout = 0, pre = 0, pim = 0;
    // phase of g relative to its mean direction, unwrapped step by step
    double phase = 0, prev = 0, pmin = 1e9, pmax = -1e9;
    const size_t a = 4000, b = n - 4000;  // stay clear of the analytic-signal edges
    for (size_t i = a; i < b; i++) {
        appe::cd z = ya[i] / xa[i];
        pin += xd[i] * xd[i];
        pout += yd[i] * yd[i];
        pre += z.real() * z.real();
        pim += z.imag() * z.imag();
        double p = std::arg(z);
        if (i > a) {
            double d = p - prev;
            while (d > kPi) d -= 2 * kPi;
            while (d < -kPi) d += 2 * kPi;
            phase += d;
        }
        prev = p;
        if (phase < pmin) pmin = phase;
        if (phase > pmax) pmax = phase;
    }
    // Paths are scaled to unit total power (Appendix E): one live path carries all of it,
    // whatever its configured dB; path 1 at -3 dB against path 2 at -300 dB is unit power.
    check(pout / pin > 0.7 && pout / pin < 1.4,
          "mean output power / input power within 0.7..1.4 of unit (unit total path power)", pout / pin, 1.0);
    // old abs(tap): pim == 0. Circular gain: pim ~ pre.
    check(pim / pre > 0.6 && pim / pre < 1.6,
          "quadrature power / in-phase power of the demodulated gain in 0.6..1.6", pim / pre, 1.0);
    check(pmax - pmin > 2.0, "demodulated gain phase wanders by more than 2 rad", pmax - pmin, 2.0);

    // Doppler spread stated directly: a zero-mean complex Gaussian gain keeps nearly all its
    // power in its variation (spectral energy off the carrier); abs(tap) has mean 0.886 of its
    // rms, leaving about 0.21 of the power in the variation.
    double mre = 0, mim = 0, cnt = 0;
    for (size_t i = a; i < b; i++) {
        appe::cd z = ya[i] / xa[i];
        mre += z.real(); mim += z.imag(); cnt += 1;
    }
    mre /= cnt; mim /= cnt;
    double var = 0;
    for (size_t i = a; i < b; i++) {
        appe::cd z = ya[i] / xa[i];
        var += (z.real() - mre) * (z.real() - mre) + (z.imag() - mim) * (z.imag() - mim);
    }
    var /= cnt;
    check(var > 0.5 * (pre + pim) / cnt, "gain variation (Doppler spread) holds most of the gain power",
          var, (pre + pim) / cnt);

    // ---- 3: static two paths ----
    m110a::WattersonChannel::Config s;
    s.sample_rate = (float)fs;
    s.doppler_spread_hz = 0.0f;
    s.delay_ms = 1.0f;  // 8 samples
    s.path1_gain_db = 0.0f;
    s.path2_gain_db = -6.0f;
    m110a::WattersonChannel st(s);
    std::vector<float> xs(x.begin(), x.begin() + 8192);
    std::vector<float> ys = st.process(xs);
    const double g2 = std::pow(10.0, -6.0 / 20.0);
    const double norm = 1.0 / std::sqrt(1.0 + g2 * g2);  // unit total power
    double worst = 0;
    for (size_t i = 200; i < 8192 - 200; i++) {
        double e = norm * (xs[i] + g2 * xs[i - 8]);
        worst = std::fmax(worst, std::fabs(ys[i] - e));
    }
    check(worst < 2e-3, "static two-path output = (x[n] + g2 x[n-8]) / sqrt(1 + g2^2) (max abs error)", worst, 2e-3);

    // ---- 4: E.5.2 rounds the delay to the nearest sample: 0.35 ms at 8 kHz is 2.8, so 3 ----
    s.delay_ms = 0.35f;
    m110a::WattersonChannel sr(s);
    ys = sr.process(xs);
    worst = 0;
    for (size_t i = 200; i < 8192 - 200; i++) {
        double e = norm * (xs[i] + g2 * xs[i - 3]);
        worst = std::fmax(worst, std::fabs(ys[i] - e));
    }
    check(worst < 2e-3, "delay 2.8 samples rounds to 3 (max abs error against x[n-3])", worst, 2e-3);

    std::printf("%s\n", fails ? "FAILED" : "all passed");
    return fails ? 1 : 0;
}

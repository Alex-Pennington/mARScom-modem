#ifndef M110A_MMSE_UNCODED_H
#define M110A_MMSE_UNCODED_H

/**
 * Probe-fitted channel, linear MMSE equaliser with soft decision feedback, for the uncoded
 * 4800 bps mode of MIL-STD-188-110A.
 *
 * 110A 5.3.2, Table VI (4800 bps, 8-PSK): the data is not coded and not interleaved (no FEC, "no
 * interleaver"), and each 48-symbol frame carries 32 unknown data symbols followed by 16 known
 * probe symbols (the scrambled zero pattern of 5.3.2.1 and 5.3.2.3). The channel gain is seen by
 * 16 known symbols in every 20 ms, about ten times per period of a 1 Hz fade.
 *
 * Why. The LMS decision-feedback equaliser (frame_dfe.h) trains on those probes and on its own
 * free 8-PSK decisions, and loses a two-path channel (0 and 2 ms) in the fades of a 0.5 Hz
 * Rayleigh process (docs/m110a-4800-fading.md). The channel fit of mmse_turbo.h (#21) does not:
 * it fits the taps of every frame by weighted least squares over a window of frames from the
 * known probes and the soft symbols, with a prior from the long-term power profile.
 *
 * What. Mode 4800 has no decoder, so the loop of mmse_turbo.h (BCJR extrinsic information as the
 * prior of the next pass) has nothing to decode with. Each pass instead
 *   1. fits the channel taps of every frame (the fit of mmse_turbo.h, copied here so that file
 *      stays the coded modes' alone);
 *   2. equalises each symbol with the MMSE filter that cancels the other symbols' soft
 *      estimates (Tuchler, Singer and Koetter 2002), the symbol's own prior left out;
 *   3. turns the filter's output and its residual variance into the posterior of the 8-PSK point
 *      (uniform prior), whose mean and variance are the soft symbol of the next pass
 *      (Options::hard: the nearest point, variance zero).
 * The last pass's equalised symbols go to the ordinary 8-PSK demapper.
 */

#include "modem/m110a_codec.h"
#include "equalizer/frame_dfe.h"

#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdint>
#include <vector>
#include <cstdio>
#include <cstdlib>

namespace m110a {
namespace mmse_unc {

using cf = std::complex<float>;
using cd = std::complex<double>;

struct Options {
    int pre = 8;            // taps before the cursor
    int post = 12;          // taps after it
    int e1 = 2, e2 = 2;     // equaliser window beyond the tap span
    bool adapt = false;     // choose the tap span from a wide fit of the first frames
    int wide_pre = 14, wide_post = 16, prefix_syms = 48000, margin = 2;
    double span_floor = 0.003;
    int profile_passes = 3;
    int span_segments = 6;  // segments of prefix_syms symbols, spread over the record, that set the span
    int iterations = 10;    // equalise + feedback passes
    int half_win = 4;       // channel fit: frames either side
    bool linear = true;     // channel fit: gain varies linearly across the window
    double slope_std = 0.3;
    bool derotate = true;   // remove the residual carrier offset before the fit
    // Run only on a channel the legacy DFE does not hold (a path beyond the main tap, or a gain that
    // varies): on a single steady path, fall back (run() returns false) so the DFE's decode of
    // that row stays as it was.
    bool only_if_needed = true;
    double need_multipath = 0.05;   // share of the tap power outside the main tap and its two neighbours
    double need_variation = 0.25;   // std / mean of the tap energy over blocks of 25 frames
    bool hard = false;      // feed back the nearest point, not the posterior mean
    double var_scale = 1.0; // scale of the residual variance in the posterior
};

struct Result {
    std::vector<cf> eq;                  // equalised, unit gain, one per input symbol (the probe value at a probe)
    double noise_var = 0;
    std::vector<double> frame_noise;     // per frame, mean (1 - mu) / mu of its data symbols
    std::vector<double> tap_power;
};

class MmseUncoded {
public:
    MmseUncoded(ModeId mode, int block_frames, const Options& o)
        : cfg_(ModeDatabase::get(mode)), o_(o), bf_(block_frames) {
        u_ = cfg_.unknown_data_len;
        k_ = cfg_.known_data_len;
        P_ = u_ + k_;
    }

    /// 4800 bps 8-PSK: 32 unknown and 16 known symbols a frame, no code.
    bool supported() const {
        return cfg_.bps == 4800 && cfg_.modulation == Modulation::PSK8 && u_ > 0 && k_ > 0 &&
               cfg_.symbol_repetition <= 1;
    }

    bool run(const std::vector<cf>& rx, Result& out) {
        if (!supported()) return false;
        Nf_ = rx.size() / P_;
        N_ = Nf_ * P_;
        if (Nf_ < 4) return false;
        pre_ = o_.adapt ? o_.wide_pre : o_.pre;
        post_ = o_.adapt ? o_.wide_post : o_.post;
        T_ = pre_ + post_ + 1;
        setup(rx);
        sm_.assign(N_, cd(0, 0));
        sv_.assign(N_, 1.0);
        for (size_t n = 0; n < N_; n++) if (known_[n]) { sm_[n] = ks_[n]; sv_[n] = 0.0; }
        {
            double pr = 0;
            for (size_t n = 0; n < N_; n++) pr += std::norm(r_[n]);
            rxpow_ = pr / N_;
        }
        pw_.assign(T_, rxpow_ / T_);
        sigma2_ = 0.02 * rxpow_;
        cfo_hz_ = 0;
        if (o_.adapt) choose_span();
        if (o_.derotate) {
            for (int pass = 0; pass < 2; pass++) {
                const int hw = o_.half_win;
                const bool lin = o_.linear;
                o_.half_win = 1;
                o_.linear = false;
                fit_channel();
                if (pass == 0) { update_profile(); fit_channel(); }
                o_.half_win = hw;
                o_.linear = lin;
                cd acc = 0;
                for (size_t f = 0; f + 2 < Nf_; f++)
                    for (int k = 0; k < T_; k++) acc += std::conj(hf_[f][k]) * hf_[f + 2][k];
                const double w = std::arg(acc) / (2.0 * P_);   // rad per symbol
                for (size_t n = 0; n < N_; n++) r_[n] *= std::polar(1.0, -w * double(n));
                cfo_hz_ += w * 2400.0 / (2.0 * M_PI);
            }
        }
        detect_hops();
        out.eq.assign(N_, cf(0, 0));
        for (int it = 0; it < o_.iterations; it++) {
            fit_channel();
            if (it == 0) {
                for (int p = 0; p < o_.profile_passes; p++) {
                    update_noise();
                    update_profile();
                    fit_channel();
                }
                update_profile();
                if (o_.only_if_needed && !needed()) return false;
            }
            update_noise();
            equalise(out.eq);
        }
        for (size_t n = 0; n < N_; n++) if (known_[n]) out.eq[n] = cf(float(ks_[n].real()), float(ks_[n].imag()));
        out.noise_var = sigma2_;
        out.tap_power = pw_;
        out.frame_noise = fnoise_;
        return true;
    }

    void debug_resid() const {
        std::vector<double> a(P_, 0.0), c(P_, 0.0);
        for (size_t n = 0; n < N_; n++) {
            cd y = 0;
            for (int k = 0; k < T_; k++) {
                const long m = long(n) - (k - pre_);
                if (m < 0 || m >= long(N_)) continue;
                y += interp_tap(n, k) * sm_[m];
            }
            a[n % P_] += std::norm(r_[n] - y); c[n % P_] += 1;
        }
        if (const char* e = std::getenv("M110A_UNC_RF")) {
            long lo = 0, hi = 0; std::sscanf(e, "%ld,%ld", &lo, &hi);
            for (long f = lo; f < hi && f < long(Nf_); f++) {
                double a1 = 0, a2 = 0;
                for (int q = 0; q < P_; q++) {
                    const size_t n = size_t(f) * P_ + q;
                    cd y = 0;
                    for (int k = 0; k < T_; k++) { const long m = long(n) - (k - pre_); if (m < 0 || m >= long(N_)) continue; y += interp_tap(n, k) * sm_[m]; }
                    (q < u_ ? a1 : a2) += std::norm(r_[n] - y);
                }
                std::fprintf(stderr, "[RF] f=%ld data %.4f probe %.4f\n", f, a1 / u_, a2 / k_);
            }
        }
        std::fprintf(stderr, "[UNC] resid by pos:");
        for (int i = 0; i < P_; i++) std::fprintf(stderr, " %.4f", a[i] / c[i]);
        std::fprintf(stderr, "\n");
    }
    /// Data frames at which the receiver's data grid stepped (BrainDecodeResult::grid_step_frames)
    void set_grid_steps(const std::vector<long>& s) { steps_ = s; }
    int taps() const { return T_; }
    const std::vector<std::vector<cd>>& frame_taps() const { return hf_; }
    int pre_taps() const { return pre_; }
    double mu_mean_ = 0;
    std::vector<double> fnoise_;
    double cfo_hz_ = 0;

private:
    ModeConfig cfg_;
    Options o_;
    int bf_;
    int u_ = 0, k_ = 0, P_ = 0, pre_ = 0, post_ = 0, T_ = 0;
    size_t Nf_ = 0, N_ = 0;
    std::vector<uint8_t> known_;          // known probe symbol
    std::vector<cd> ks_;                  // its value
    std::vector<uint8_t> scr_;            // scrambler value per symbol
    std::vector<cd> r_;                   // received
    std::vector<cd> sm_;                  // soft symbol mean
    std::vector<double> sv_;              // soft symbol variance
    std::vector<std::vector<cd>> hf_;     // channel taps per frame centre
    std::vector<double> pw_;              // mean tap power
    std::vector<long> steps_;
    std::vector<int> seg_;                // fit segment of each frame: grid steps separate segments
    double sigma2_ = 0.1;
    double rxpow_ = 1.0;

    static cd pt(int idx) {
        const double a = idx * M_PI / 4.0;
        return cd(std::cos(a), std::sin(a));
    }

    void setup(const std::vector<cf>& rx) {
        DataScramblerFixed sc;
        known_.assign(N_, 0);
        ks_.assign(N_, cd(0, 0));
        scr_.assign(N_, 0);
        r_.assign(N_, cd(0, 0));
        for (size_t n = 0; n < N_; n++) {
            r_[n] = cd(rx[n].real(), rx[n].imag());
            scr_[n] = static_cast<uint8_t>(sc.at(static_cast<int>(n % 160)));
            const size_t pos = n % P_, f = n / P_;
            if (pos >= static_cast<size_t>(u_) && !block_boundary_probe(static_cast<int>(f), bf_)) {
                known_[n] = 1;
                ks_[n] = pt(scr_[n]);
            }
        }
    }

    // ---- channel fit -------------------------------------------------------------------
    // Row n: r[n] = sum_k hf[k] * s[n - (k - pre)],  k = 0..T-1.
    // Each frame's rows are summed into moments (about the frame centre, tau in frames); a
    // window of frames is then solved for the taps at its centre frame and their slope.
    struct Moments {
        std::vector<cd> M0, M1, M2, b0, b1;
    };

    void frame_moments(size_t f, Moments& m, bool lin) const {
        const int T = T_, P = P_;
        const size_t TT = static_cast<size_t>(T) * T;
        m.M0.assign(TT, cd(0, 0));
        m.b0.assign(T, cd(0, 0));
        if (lin) { m.M1.assign(TT, cd(0, 0)); m.M2.assign(TT, cd(0, 0)); m.b1.assign(T, cd(0, 0)); }
        std::vector<cd> x(T);
        std::vector<double> vv(T);
        std::vector<int> nz;
        nz.reserve(T);
        const double cen = f * P + (P - 1) * 0.5;
        for (int p = 0; p < P; p++) {
            const long n = static_cast<long>(f) * P + p;
            double vs = 0;
            for (int k = 0; k < T; k++) {
                const long mm = n - (k - pre_);
                if (mm < 0 || mm >= static_cast<long>(N_)) { x[k] = 0; vv[k] = 0; }
                else { x[k] = sm_[mm]; vv[k] = sv_[mm]; }
                vs += vv[k] * pw_[k];
            }
            const double w = 1.0 / (sigma2_ + vs);
            const double tau = (n - cen) / P;     // in frames
            // Before the first decode the soft mean is zero but at the probes: a zero x adds only
            // zeros to the sums below, so those terms are left out (the same sums)
            nz.clear();
            for (int b = 0; b < T; b++) if (x[b] != cd(0, 0)) nz.push_back(b);
            for (int a = 0; a < T; a++) {
                if (x[a] != cd(0, 0)) {
                    const cd xa = std::conj(x[a]) * w;
                    const cd xr = xa * r_[n];
                    m.b0[a] += xr;
                    if (lin) m.b1[a] += xr * tau;
                    cd* r0 = &m.M0[a * T];
                    for (int b : nz) r0[b] += xa * x[b];
                    if (lin) {
                        cd* r1 = &m.M1[a * T];
                        cd* r2 = &m.M2[a * T];
                        for (int b : nz) { const cd t = xa * x[b] * tau; r1[b] += t; r2[b] += t * tau; }
                    }
                }
                const double dv = w * vv[a];
                m.M0[a * T + a] += dv;
                if (lin) { m.M1[a * T + a] += dv * tau; m.M2[a * T + a] += dv * tau * tau; }
            }
        }
    }

    /// Fit frames [fa, fb) (the window reaches beyond them where the record does).
    void fit_channel(size_t fa = 0, size_t fb = 0) {
        if (fb == 0 || fb > Nf_) fb = Nf_;
        const int T = T_;
        const bool lin = o_.linear;
        const int nu = lin ? 2 : 1;
        const int W = o_.half_win;
        const size_t ring = static_cast<size_t>(2 * W + 1);
        std::vector<Moments> mo(ring);
        std::vector<long> have(ring, -1);
        if (hf_.size() != Nf_) hf_.assign(Nf_, std::vector<cd>(T));
        for (size_t f = fa; f < fb; f++) hf_[f].assign(T, cd(0, 0));
        const int NT = nu * T;
        std::vector<cd> A(static_cast<size_t>(NT) * NT), bb(NT), sol;
        for (size_t f0 = fa; f0 < fb; f0++) {
            std::fill(A.begin(), A.end(), cd(0, 0));
            std::fill(bb.begin(), bb.end(), cd(0, 0));
            const long lo = std::max<long>(0, long(f0) - W), hi = std::min<long>(long(Nf_) - 1, long(f0) + W);
            for (long f = lo; f <= hi; f++) {
                if (!seg_.empty() && seg_[f] != seg_[f0]) continue;
                const size_t slot = static_cast<size_t>(f) % ring;
                if (have[slot] != f) { frame_moments(static_cast<size_t>(f), mo[slot], lin); have[slot] = f; }
                const Moments& m = mo[slot];
                const double d = double(f - long(f0));
                const double om = 1.0 - std::fabs(d) / (W + 1.0);
                for (int a = 0; a < T; a++) {
                    for (int b = 0; b < T; b++) {
                        const cd m0 = m.M0[a * T + b];
                        A[a * NT + b] += om * m0;
                        if (lin) {
                            const cd m1 = m.M1[a * T + b] + d * m0;
                            const cd m2 = m.M2[a * T + b] + 2.0 * d * m.M1[a * T + b] + d * d * m0;
                            A[a * NT + T + b] += om * m1;
                            A[(T + a) * NT + b] += om * m1;
                            A[(T + a) * NT + T + b] += om * m2;
                        }
                    }
                    bb[a] += om * m.b0[a];
                    if (lin) bb[T + a] += om * (m.b1[a] + d * m.b0[a]);
                }
            }
            // prior: tap k ~ CN(0, pw_k); its slope per frame ~ CN(0, pw_k slope_std^2)
            for (int a = 0; a < T; a++) {
                A[a * NT + a] += 1.0 / pw_[a];
                if (lin) A[(T + a) * NT + T + a] += 1.0 / (pw_[a] * o_.slope_std * o_.slope_std);
            }
            if (!solve_hpd(A, bb, NT, sol)) continue;
            for (int a = 0; a < T; a++) hf_[f0][a] = sol[a];
        }
    }

    // The receiver's data grid steps by about a whole path (brain_decoder.h DataGrid, "grid step":
    // 4.75 symbols for 2 ms) when the strong path changes. The symbols from that frame on are
    // sampled on the new grid, so the taps change at once and a fit window that spans the frame
    // smears both sides (the fit residual runs 20 times its level for 8 frames either side).
    // The decoder reports the frames; a fit window ends there.
    void detect_hops() {
        seg_.clear();
        hops_ = 0;
        if (steps_.empty()) return;
        std::vector<int> seg(Nf_, 0);
        int id = 0;
        size_t i = 0;
        std::vector<long> st(steps_);
        std::sort(st.begin(), st.end());
        for (size_t f = 0; f < Nf_; f++) {
            while (i < st.size() && st[i] <= long(f)) { if (st[i] > 0) id++; i++; }
            seg[f] = id;
        }
        hops_ = id;
        if (id > 0) seg_ = seg;
    }
public:
    int hops_ = 0;
private:

    // Fit segments of frames spread over the record over a wide span and keep the span that holds
    // the taps with power in any of them. The receiver's symbol grid steps by whole paths (+-4.75
    // symbols for 2 ms, brain_decoder.h "grid step") as the strong path changes, so the taps sit
    // at different places in different seconds: a span fitted to the first 20 s alone misses them.
    void choose_span() {
        const size_t seg = std::min(Nf_, static_cast<size_t>(o_.prefix_syms / P_ + 1));
        const size_t nseg = std::max<size_t>(1, std::min<size_t>(o_.span_segments, Nf_ / seg));
        hf_.assign(Nf_, std::vector<cd>(T_));
        std::vector<double> share(T_, 0.0);
        for (size_t s = 0; s < nseg; s++) {
            const size_t fa = nseg > 1 ? (Nf_ - seg) * s / (nseg - 1) : 0, fb = fa + seg;
            fit_channel(fa, fb);
            for (int p = 0; p < o_.profile_passes; p++) {
                update_noise(fa * P_, fb * P_);
                update_profile(fa, fb);
                fit_channel(fa, fb);
            }
            update_profile(fa, fb);
            double tot = 0;
            for (double p : pw_) tot += p;
            for (int k = 0; k < T_; k++) share[k] = std::max(share[k], pw_[k] / tot);
        }
        int kmin = T_, kmax = -1;
        for (int k = 0; k < T_; k++)
            if (share[k] >= o_.span_floor) { kmin = std::min(kmin, k); kmax = std::max(kmax, k); }
        if (kmax < 0) { kmin = pre_; kmax = pre_; }
        const int old_pre = pre_;
        const int lmin = std::max(-pre_, kmin - old_pre - o_.margin), lmax = std::min(post_, kmax - old_pre + o_.margin);
        const int npre = std::max(0, -lmin), npost = std::max(0, lmax);
        std::vector<double> npw(npre + npost + 1);
        for (int k = 0; k < static_cast<int>(npw.size()); k++) npw[k] = pw_[k - npre + old_pre];
        pre_ = npre;
        post_ = npost;
        T_ = npre + npost + 1;
        pw_ = npw;
        hf_.clear();
    }

    void update_profile(size_t fa = 0, size_t fb = 0) {
        if (fb == 0 || fb > Nf_) fb = Nf_;
        std::vector<double> p(T_, 0.0);
        for (size_t f = fa; f < fb; f++) for (int k = 0; k < T_; k++) p[k] += std::norm(hf_[f][k]);
        double tot = 0;
        for (int k = 0; k < T_; k++) { p[k] /= (fb - fa); tot += p[k]; }
        for (int k = 0; k < T_; k++) pw_[k] = std::max(p[k], 1e-3 * tot + 1e-9);
    }

    // noise variance: the residual of the fit, less what the uncertain symbols contribute
    void update_noise(size_t na = 0, size_t nb = 0) {
        if (nb == 0 || nb > N_) nb = N_;
        double acc = 0, cnt = 0;
        for (size_t n = na; n < nb; n++) {
            cd y = 0;
            double vs = 0;
            for (int k = 0; k < T_; k++) {
                const long m = long(n) - (k - pre_);
                if (m < 0 || m >= long(N_)) continue;
                y += interp_tap(n, k) * sm_[m];
                vs += sv_[m] * pw_[k];
            }
            const double e = std::norm(r_[n] - y);
            // the expected residual is sigma2 plus what the symbols still uncertain contribute
            acc += e - vs; cnt += 1;
        }
        if (cnt > 100) sigma2_ = std::max(0.002 * rxpow_, std::min(0.2 * rxpow_, acc / cnt));
    }

    cd interp_tap(size_t n, int k) const {
        const double cen = (P_ - 1) * 0.5;
        const double pos = (double(n) - cen) / P_;   // frame coordinate of n relative to centre of frame 0
        long f0 = static_cast<long>(std::floor(pos));
        if (f0 < 0) return hf_[0][k];
        if (f0 >= long(Nf_) - 1) return hf_[Nf_ - 1][k];
        const double a = pos - f0;
        if (!seg_.empty() && seg_[f0] != seg_[f0 + 1]) return a < 0.5 ? hf_[f0][k] : hf_[f0 + 1][k];
        return hf_[f0][k] * (1 - a) + hf_[f0 + 1][k] * a;
    }

    // The channel the first fit finds: a second path, or a gain that moves.
    bool needed() {
        double tot = 0, best = 0;
        for (int k = 0; k < T_; k++) tot += pw_[k];
        for (int k = 0; k < T_; k++) {
            double w = 0;
            for (int d = -1; d <= 1; d++) if (k + d >= 0 && k + d < T_) w += pw_[k + d];
            best = std::max(best, w);
        }
        mp_ = 1.0 - best / tot;
        const size_t B = 25;
        double sum = 0, sum2 = 0, nb = 0;
        for (size_t f0 = 0; f0 + B <= Nf_; f0 += B) {
            double e = 0;
            for (size_t f = f0; f < f0 + B; f++) for (int k = 0; k < T_; k++) e += std::norm(hf_[f][k]);
            e /= B;
            sum += e; sum2 += e * e; nb += 1;
        }
        cv_ = 0;
        if (nb > 1) { const double m = sum / nb; cv_ = std::sqrt(std::max(0.0, sum2 / nb - m * m)) / m; }
        return mp_ > o_.need_multipath || cv_ > o_.need_variation;
    }
public:
    double mp_ = 0, cv_ = 0;
private:

    // ---- equaliser ---------------------------------------------------------------------
    // The filter of mmse_turbo.h, one pass; the symbol posterior replaces the decoder.
    void equalise(std::vector<cf>& eq) {
        const int T = T_;
        const int Q = post_, Pp = pre_;
        const int j0 = -(Pp + o_.e1);
        const int Nw = T + o_.e1 + o_.e2;
        const int K = Nw + T - 1;
        const int c0 = j0 - Q;
        const int cn = -c0;
        std::vector<cd> g(T), R(static_cast<size_t>(Nw) * Nw), y(Nw), hc(Nw), x(Nw), gg(static_cast<size_t>(T) * T);
        std::vector<double> Lam(K);
        std::vector<cd> mean(K);
        std::vector<cd> nsm(N_);
        std::vector<double> nsv(N_);
        double mu_sum = 0, mu_cnt = 0;
        fnoise_.assign(Nf_, 0.0);
        for (size_t n = 0; n < N_; n++) {
            nsm[n] = sm_[n];
            nsv[n] = sv_[n];
            if (known_[n]) continue;   // a known probe is not equalised; one left out as unknown (a block-boundary probe) is, like data
            for (int t = 0; t < T; t++) g[t] = interp_tap(n, T - 1 - t);
            for (int c = 0; c < K; c++) {
                const long m = long(n) + c + c0;
                if (m < 0 || m >= long(N_)) { Lam[c] = 0; mean[c] = 0; }
                else { Lam[c] = sv_[m]; mean[c] = sm_[m]; }
            }
            Lam[cn] = 1.0;
            mean[cn] = 0;
            for (int i = 0; i < Nw; i++) {
                cd acc = 0;
                for (int t = 0; t < T; t++) acc += g[t] * mean[i + t];
                const long m = long(n) + j0 + i;
                y[i] = (m < 0 || m >= long(N_)) ? cd(0, 0) : r_[m] - acc;
                const int t = cn - i;
                hc[i] = (t >= 0 && t < T) ? g[t] : cd(0, 0);
            }
            for (int dd = 0; dd < T; dd++)
                for (int t = 0; t + dd < T; t++) gg[static_cast<size_t>(dd) * T + t] = g[t] * std::conj(g[t + dd]);
            for (int i = 0; i < Nw; i++) {
                for (int i2 = 0; i2 <= i; i2++) {
                    cd acc = 0;
                    const int dd = i - i2;
                    if (dd < T) {
                        const cd* c = &gg[static_cast<size_t>(dd) * T];
                        for (int t = 0; t + dd < T; t++) acc += c[t] * Lam[i + t];
                    }
                    if (i == i2) acc += sigma2_;
                    R[i * Nw + i2] = acc;
                    R[i2 * Nw + i] = std::conj(acc);
                }
            }
            if (!chol_solve(R, hc, Nw, x)) {
                eq[n] = cf(0, 0);
                if (n % P_ < size_t(u_)) fnoise_[n / P_] += 1.0 / double(u_);
                continue;
            }
            cd mu_c = 0, z = 0;
            for (int i = 0; i < Nw; i++) { mu_c += std::conj(hc[i]) * x[i]; z += std::conj(x[i]) * y[i]; }
            double mu = mu_c.real();
            mu = std::max(1e-4, std::min(1.0 - 1e-6, mu));
            const cd zn = z / mu;
            eq[n] = cf(float(zn.real()), float(zn.imag()));
            mu_sum += mu; mu_cnt += 1;
            const double var = std::max(1e-3, (1.0 - mu) / mu);
            if (n % P_ < size_t(u_)) fnoise_[n / P_] += var / double(u_);
            // posterior of the transmitted point (the scrambled 8-PSK symbol), uniform prior
            const double v = var * o_.var_scale;
            double lp[8], mx = -1e300;
            for (int c = 0; c < 8; c++) { lp[c] = -std::norm(zn - pt(c)) / v; mx = std::max(mx, lp[c]); }
            if (o_.hard) {
                int b = 0;
                for (int c = 1; c < 8; c++) if (lp[c] > lp[b]) b = c;
                nsm[n] = pt(b);
                nsv[n] = 0.0;
            } else {
                double tot = 0;
                cd m = 0;
                for (int c = 0; c < 8; c++) { lp[c] = std::exp(lp[c] - mx); tot += lp[c]; m += lp[c] * pt(c); }
                m /= tot;
                nsm[n] = m;
                nsv[n] = std::max(0.0, 1.0 - std::norm(m));
            }
        }
        sm_ = nsm;
        sv_ = nsv;
        mu_mean_ = mu_cnt ? mu_sum / mu_cnt : 0;
    }

    // ---- linear algebra ----------------------------------------------------------------
    static bool chol_solve(std::vector<cd>& A, const std::vector<cd>& b, int n, std::vector<cd>& x) {
        // in place lower Cholesky of the Hermitian positive definite A (lower triangle used)
        for (int j = 0; j < n; j++) {
            double d = A[j * n + j].real();
            for (int k = 0; k < j; k++) d -= std::norm(A[j * n + k]);
            if (d <= 1e-12) return false;
            d = std::sqrt(d);
            A[j * n + j] = d;
            for (int i = j + 1; i < n; i++) {
                cd s = A[i * n + j];
                for (int k = 0; k < j; k++) s -= A[i * n + k] * std::conj(A[j * n + k]);
                A[i * n + j] = s / d;
            }
        }
        x.assign(n, 0);
        for (int i = 0; i < n; i++) {
            cd s = b[i];
            for (int k = 0; k < i; k++) s -= A[i * n + k] * x[k];
            x[i] = s / A[i * n + i].real();
        }
        for (int i = n - 1; i >= 0; i--) {
            cd s = x[i];
            for (int k = i + 1; k < n; k++) s -= std::conj(A[k * n + i]) * x[k];
            x[i] = s / A[i * n + i].real();
        }
        return true;
    }

    static bool solve_hpd(std::vector<cd> A, const std::vector<cd>& b, int n, std::vector<cd>& x) {
        // Hermitian by construction up to rounding: symmetrise, then Cholesky
        for (int i = 0; i < n; i++)
            for (int j = 0; j < i; j++) {
                const cd m = 0.5 * (A[i * n + j] + std::conj(A[j * n + i]));
                A[i * n + j] = m;
            }
        return chol_solve(A, b, n, x);
    }
};

}  // namespace mmse_unc
}  // namespace m110a

#endif

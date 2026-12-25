#ifndef M110A_MMSE_TURBO_H
#define M110A_MMSE_TURBO_H

/**
 * Probe-anchored channel estimate, linear MMSE equaliser with soft decision feedback and a
 * BCJR decoder of the MIL-STD-188-110A rate-1/2 K=7 code (Table C-III), run as a turbo loop.
 *
 * Why. The LMS decision-feedback equaliser (frame_dfe.h) loses a fast-fading channel in a deep
 * fade; the known probes of 5.3.2 (16 of every 48 symbols in 2400 bps, 20 of 40 in 1200 and
 * 600 bps) see the channel often enough to follow it, but only an estimator that fits the
 * channel to them (and, once the code has decided the data, to the data too) uses them well.
 * The same approach decodes the 110B Appendix C Poor channel (third_party/m110b-appc).
 *
 * What. The whole record of data and probe symbols is taken at once. Each pass
 *   1. fits the channel taps of every frame by weighted least squares over a window of frames,
 *      from the probes and the soft symbols (mean and variance) the decoder has so far;
 *   2. equalises each symbol with the MMSE filter that cancels the other symbols' soft
 *      estimates (Tuchler, Singer and Koetter, "Turbo equalization", 2002);
 *   3. forms bit LLRs, deinterleaves per interleaver block, runs the BCJR, interleaves the
 *      extrinsic LLRs and turns them back into soft symbols.
 * The last pass's bit LLRs go to the ordinary Viterbi path as soft bits.
 *
 * Standalone: it uses only the codec's tables, scrambler and interleaver, not m110b-appc.
 */

#include "modem/m110a_codec.h"
#include "modem/viterbi.h"
#include "equalizer/frame_dfe.h"

#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdint>
#include <vector>

namespace m110a {
namespace mmse {


using cf = std::complex<float>;
using cd = std::complex<double>;

struct Options {
    int pre = 3;            // taps before the cursor
    int post = 9;           // taps after it
    int e1 = 2, e2 = 2;     // equaliser window beyond the tap span
    bool adapt = true;      // choose the tap span from a wide fit of the first frames
    int wide_pre = 14, wide_post = 16, prefix_syms = 48000, margin = 2;
    double span_floor = 0.003;  // taps below this share of the total power do not set the span
    // block-incremental form: the span the first window gives holds at least this many taps either
    // side of the cursor. The whole-record span reads 20 s of the burst; a path faded through the first
    // window (4.8 s) is not in the span that window gives, and the span is not chosen again. MIL-STD-188-110A
    // Table XX's longest path delay is 5 ms = 12 symbols at 2400 symbols/s, and the cursor may sit on
    // either path: 12 taps either side, and the 2 of margin the whole-record span adds
    int stream_min_pre = 14, stream_min_post = 14;
    // whole-record form: the span the first prefix_syms symbols give holds at least stream_min_pre and
    // stream_min_post taps too. A path that is in a fade over the prefix is under the floor of the
    // wide fit and left out of the span for the whole record; with the block form's floor it is in
    // (docs/m110a-poor-channel.md, Span and passes of 600S, 1200S and 2400S)
    bool whole_min_span = false;
    int profile_passes = 3; // first-pass fits that refine the tap power profile and noise
    int iterations = 4;     // equalise + decode passes
    int half_win = 4;       // channel fit: frames either side
    bool linear = true;     // channel fit: gain varies linearly across the window
    double slope_std = 0.3; // channel fit prior: relative change of a tap per frame
    double noise_scale = 1.0;   // the noise on the diagonal of the equaliser's covariance, times this
    // block-incremental form, modes with symbol repetition: the left guard of a block's BCJR is 48
    // trellis steps after the repeats are combined (96 LLRs times the repetition). false: 96 LLRs
    // before combining, which is 24 steps at 300 bps and 12 at 150 bps
    bool repeat_guard = true;
    // The next three choose the equaliser's form. The defaults are the earlier form; cheaper()
    // sets the cheaper one, which reads a burst differently in the last bits and is taken only
    // where its deliveries were compared (docs/m110a-mmse-stream.md, Cost).
    // One banded factor of the received symbols' covariance per span of frames, every symbol of the
    // span read from it. false: one filter of taps + e1 + e2 rows built and factored per symbol
    bool block_filter = false;
    // block-incremental form: first-pass profile refinements of a block after the first, whose
    // profile starts from the previous block's and not flat (profile_passes: the first block's)
    int stream_profile_passes = 3;
    // whole-record form: the wide fit that chooses the span fits every span_step-th frame of the
    // prefix (the profile is a mean over them; the taps between are interpolated for the noise)
    int span_step = 1;
    Options& cheaper() { block_filter = true; stream_profile_passes = 1; span_step = 4; return *this; }
    // test aids: use the true symbols
    bool derotate = true;   // remove the residual carrier offset before the fit
    bool genie_est = false; // channel fit from the true symbols
    bool genie_fb = false;  // feedback of the true symbols
};

/// The work done, in complex multiply-adds counted at the loops (not timed): what the cost of a
/// decode is made of, the same on every host. docs/m110a-mmse-stream.md, Cost.
struct Work {
    uint64_t moments = 0;     // channel fit: frame moments
    uint64_t assemble = 0;    // channel fit: the window's normal equations
    uint64_t solve = 0;       // channel fit: their Cholesky solution
    uint64_t filter = 0;      // equaliser: covariance, factor and per-symbol solutions
    uint64_t decode = 0;      // BCJR: branch products
    uint64_t blocks = 0;      // block-incremental form: blocks decoded
    uint64_t madds() const { return moments + assemble + solve + filter + decode; }
};

struct Result {
    std::vector<cf> eq;                  // equalised, unit gain, one per input symbol (0 at a probe)
    std::vector<soft_bit_t> soft;        // bit LLRs of the last pass, in demap_frames order, +/-127
    // The last pass's a-posteriori LLR of each info bit (log P(0) / P(1), detail::bcjr),
    // times the filter's noise over the residual of the fit where the bound holds the first under
    // the second (as frame_noise_fit: the LLRs were formed with less noise than the signal carries).
    // 1 / (1 + exp |LLR|) is the decoder's own probability that the bit is wrong: an error event
    // of a few bits leaves LLRs near 0 where it happened, which no noise reading shows.
    std::vector<float> info_llr;
    double noise_var = 0;
    // The equaliser's own noise estimate per frame, from the last pass: the mean over the frame's
    // data symbols of the residual variance (1 - mu) / mu of the unit-gain output (signal power 1).
    // 1 / frame_noise is the frame's post-equalisation SNR, linear.
    std::vector<double> frame_noise;
    // The same with the noise the channel fit measured. The filter's noise is held between 0.002 and
    // 0.2 of the received power (update_noise), so under about 6 dB Es/N0 frame_noise is computed
    // with less noise than the signal carries and reads a SNR the signal does not have, however
    // wrong the decode. frame_noise_fit is the output noise of the same filter with the residual
    // of the fit in the bound's place: (1 - mu) / mu + (residual - filter noise) |x|^2 / mu^2,
    // for filter x. It equals frame_noise where the bound does not hold the noise down (and
    // Options::noise_scale is 1: the filter noise is the one on the filter's diagonal).
    std::vector<double> frame_noise_fit;
    std::vector<double> tap_power;       // mean |h|^2 per tap of the last fit
};

namespace detail {

struct Cand { int m; int nb; int bit[3]; };

inline double lse2(double a, double b) {
    const double m = std::max(a, b);
    if (m < -1e30) return m;
    return m + std::log1p(std::exp(-std::fabs(a - b)));
}

/// Trellis of the encoder (viterbi.h ConvEncoder): memory 6 bits, input enters at bit 6.
struct Trellis {
    int next[64][2];
    int g1[64][2], g2[64][2];
    Trellis() {
        auto par = [](int x) { x ^= x >> 4; x ^= x >> 2; x ^= x >> 1; return x & 1; };
        for (int M = 0; M < 64; M++)
            for (int u = 0; u < 2; u++) {
                const int R = (u << 6) | M;
                next[M][u] = R >> 1;
                g1[M][u] = par(R & VITERBI_G1);
                g2[M][u] = par(R & VITERBI_G2);
            }
    }
};

/// BCJR over the coded-bit LLRs L (2 per info bit, LLR = log P(0)/P(1)); writes the
/// extrinsic LLRs of the coded bits to ext, and the a-posteriori LLRs of the info bits to app.
inline void bcjr(const std::vector<float>& L, std::vector<float>& ext, std::vector<float>* app,
                 size_t chunk = 1024, size_t guard = 48) {
    static const Trellis T;
    const size_t nb = L.size() / 2;
    ext.assign(L.size(), 0.0f);
    if (app) app->assign(nb, 0.0f);
    std::vector<float> alpha, beta;
    // The branch metric depends on the two coded bits of the branch only: four values per step
    std::vector<float> gtab;
    size_t gbase = 0;
    auto gam = [&](size_t i, int M, int u) {
        return gtab[(i - gbase) * 4 + static_cast<size_t>(2 * T.g1[M][u] + T.g2[M][u])];
    };
    for (size_t a = 0; a < nb; a += chunk) {
        const size_t b = std::min(nb, a + chunk);
        const size_t s0 = a > guard ? a - guard : 0;
        const size_t s1 = std::min(nb, b + guard);
        const size_t n = s1 - s0;
        gbase = s0;
        gtab.resize(n * 4);
        for (size_t i = 0; i < n; i++)
            for (int c1 = 0; c1 < 2; c1++)
                for (int c2 = 0; c2 < 2; c2++) {
                    const float a = 0.5f * ((1 - 2 * c1) * L[2 * (s0 + i)] + (1 - 2 * c2) * L[2 * (s0 + i) + 1]);
                    gtab[i * 4 + static_cast<size_t>(2 * c1 + c2)] = std::exp(std::max(-30.0f, std::min(30.0f, a)));
                }
        alpha.assign((n + 1) * 64, 0.0f);
        beta.assign((n + 1) * 64, 0.0f);
        if (s0 == 0) alpha[0] = 1.0f; else std::fill(alpha.begin(), alpha.begin() + 64, 1.0f / 64);
        std::fill(beta.begin() + n * 64, beta.end(), 1.0f / 64);
        for (size_t i = 0; i < n; i++) {
            float* al = &alpha[i * 64];
            float* an = &alpha[(i + 1) * 64];
            for (int M = 0; M < 64; M++) {
                if (al[M] == 0.0f) continue;
                for (int u = 0; u < 2; u++) an[T.next[M][u]] += al[M] * gam(s0 + i, M, u);
            }
            float s = 0;
            for (int M = 0; M < 64; M++) s += an[M];
            const float inv = s > 0 ? 1.0f / s : 1.0f;
            for (int M = 0; M < 64; M++) an[M] *= inv;
        }
        for (size_t i = n; i-- > 0;) {
            float* bn = &beta[(i + 1) * 64];
            float* bp = &beta[i * 64];
            for (int M = 0; M < 64; M++) {
                float acc = 0;
                for (int u = 0; u < 2; u++) acc += gam(s0 + i, M, u) * bn[T.next[M][u]];
                bp[M] = acc;
            }
            float s = 0;
            for (int M = 0; M < 64; M++) s += bp[M];
            const float inv = s > 0 ? 1.0f / s : 1.0f;
            for (int M = 0; M < 64; M++) bp[M] *= inv;
        }
        for (size_t k = a; k < b; k++) {
            const size_t i = k - s0;
            double w1[2] = {0, 0}, w2[2] = {0, 0}, wu[2] = {0, 0};
            for (int M = 0; M < 64; M++) {
                const float al = alpha[i * 64 + M];
                if (al == 0.0f) continue;
                for (int u = 0; u < 2; u++) {
                    const double w = double(al) * gam(k, M, u) * beta[(i + 1) * 64 + T.next[M][u]];
                    w1[T.g1[M][u]] += w;
                    w2[T.g2[M][u]] += w;
                    wu[u] += w;
                }
            }
            const double tiny = 1e-30;
            auto llr = [&](const double* w) { return float(std::log((w[0] + tiny) / (w[1] + tiny))); };
            auto cl = [](float x) { return std::max(-20.0f, std::min(20.0f, x)); };
            ext[2 * k] = cl(llr(w1) - L[2 * k]);
            ext[2 * k + 1] = cl(llr(w2) - L[2 * k + 1]);
            if (app) (*app)[k] = llr(wu);
        }
    }
}

}  // namespace detail

class MmseTurbo {
public:
    MmseTurbo(ModeId mode, int block_frames, const Options& o)
        : cfg_(ModeDatabase::get(mode)), il_(cfg_.interleaver), o_(o), bf_(block_frames) {
        u_ = cfg_.unknown_data_len;
        k_ = cfg_.known_data_len;
        P_ = u_ + k_;
        switch (cfg_.modulation) {
            case Modulation::PSK8:
                for (int m = 0; m < 8; m++) {
                    const int tb = INV_MGD3[m];
                    cand_.push_back({m, 3, {(tb >> 2) & 1, (tb >> 1) & 1, tb & 1}});
                }
                break;
            case Modulation::QPSK:
                for (int q = 0; q < 4; q++) {
                    const int db = INV_MGD2[q];
                    cand_.push_back({q * 2, 2, {(db >> 1) & 1, db & 1, 0}});
                }
                break;
            default:
                cand_.push_back({0, 1, {0, 0, 0}});
                cand_.push_back({4, 1, {1, 0, 0}});
                break;
        }
        nbm_ = cand_[0].nb;
    }

    /// The zero interleave of 600, 1200 and 2400 bps (110C 5.3.2.3.4), which shares the short
    /// interleaver's D1/D2: the coded bits are read in the order they were sent. The caller decides
    /// it from the first block (M110ACodec::select_zero_interleave) before the first decode.
    void set_zero_interleave() {
        cfg_.interleaver.row_inc = 0;
        cfg_.interleaver.col_inc = 0;
        il_ = MultiModeInterleaver(cfg_.interleaver);
    }

    /// False when the mode is outside what this decodes (75 bps Walsh, no FEC, no probes).
    bool supported() const {
        // Symbol repetition (300L x2, 150L x4, MIL-STD-188-110A 5.3.2.3.4 and Table XII: each coded bit
        // pair repeated before the interleaver) is combined in the loop; the 75 bps Walsh modes are not.
        return u_ > 0 && k_ > 0 && cfg_.symbol_repetition >= 1 && cfg_.symbol_repetition <= 4 &&
               (cfg_.symbol_repetition == 1 || cfg_.modulation == Modulation::BPSK) && cfg_.bps != 4800;
    }

    /// rx: data and probe symbols from data symbol 0 (as demap_frames reads them). truth, when
    /// given, holds the transmitted symbols (test aid).
    bool run(const std::vector<cf>& rx, Result& out, const std::vector<cf>* truth = nullptr) {
        if (!supported()) return false;
        work_ = Work();
        streaming_ = false;
        Nf_ = rx.size() / P_;
        N_ = Nf_ * P_;
        if (Nf_ < 4) return false;
        pre_ = o_.adapt ? o_.wide_pre : o_.pre;
        post_ = o_.adapt ? o_.wide_post : o_.post;
        T_ = pre_ + post_ + 1;
        setup(rx, truth);
        sm_.assign(N_, cd(0, 0));
        sv_.assign(N_, 1.0);
        for (size_t n = 0; n < N_; n++) if (known_[n]) { sm_[n] = ks_[n]; sv_[n] = 0.0; }
        const size_t D = Nf_ * u_;
        const size_t Ncb = D * nbm_;
        const size_t Bsz = static_cast<size_t>(il_.block_size());
        const size_t Nblk = (Ncb + Bsz - 1) / Bsz;
        std::vector<float> ext_il(Nblk * Bsz, 0.0f);   // decoder extrinsic, interleaved order
        std::vector<float> chan(Nblk * Bsz, 0.0f);     // equaliser LLR, interleaved order
        {
            double pr = 0;
            for (size_t n = 0; n < N_; n++) pr += std::norm(r_[n]);
            rxpow_ = pr / N_;
        }
        pw_.assign(T_, rxpow_ / T_);
        sigma2_ = 0.02 * rxpow_;
        sigma2_fit_ = sigma2_;
        cfo_hz_ = 0;
        if (o_.adapt) choose_span();
        if (o_.adapt && o_.whole_min_span) ensure_span(o_.stream_min_pre, o_.stream_min_post);
        if (o_.derotate) derotate_passes();
        out.eq.assign(N_, cf(0, 0));
        for (int it = 0; it < o_.iterations; it++) {
            if (o_.genie_est && truth) {
                const auto sm = sm_;
                const auto sv = sv_;
                set_genie();
                fit_channel();
                if (it == 0) { update_profile(); fit_channel(); }
                update_noise();
                sm_ = sm;
                sv_ = sv;
            } else {
                fit_channel();
                if (it == 0) {
                    for (int p = 0; p < o_.profile_passes; p++) {
                        update_noise();
                        update_profile();
                        fit_channel();
                    }
                }
                update_noise();
            }
            fit_pass_ = it + 1 == o_.iterations;
            equalise(chan, out.eq);
            // The last pass's soft bits are the result; its decode would feed a pass that does not
            // run, and is run only for the LLRs of the info bits (Result::info_llr), where the bit
            // pairs are sent once
            const size_t rep = static_cast<size_t>(std::max(1, cfg_.symbol_repetition));
            const bool last = it + 1 == o_.iterations;
            if (last && rep != 1 && !(o_.genie_fb && truth)) break;
            // decode
            std::vector<float> dil(Nblk * Bsz), ll;
            for (size_t b = 0; b < Nblk; b++) {
                std::vector<float> blk(chan.begin() + b * Bsz, chan.begin() + (b + 1) * Bsz);
                auto d = il_.deinterleave_float(blk);
                std::copy(d.begin(), d.end(), dil.begin() + b * Bsz);
            }
            std::vector<float> ext, app;
            if (rep == 1) {
                detail::bcjr(dil, ext, last ? &app : nullptr);
                work_.decode += bcjr_work(dil.size());
            } else {
                // Each coded bit pair (G1,G2) is sent rep times in a row before the interleaver, so
                // after the deinterleaver the copies of a bit are 2 apart. The decoder sees their
                // summed LLRs; the extrinsic of one copy is the decoder's own plus its siblings'.
                const size_t npair = dil.size() / (2 * rep);
                std::vector<float> comb(2 * npair, 0.0f), ext_c;
                for (size_t p = 0; p < npair; p++)
                    for (size_t j = 0; j < rep; j++)
                        for (size_t c = 0; c < 2; c++) comb[2 * p + c] += dil[2 * rep * p + 2 * j + c];
                detail::bcjr(comb, ext_c, nullptr);
                work_.decode += bcjr_work(comb.size());
                ext.assign(dil.size(), 0.0f);
                for (size_t p = 0; p < npair; p++)
                    for (size_t j = 0; j < rep; j++)
                        for (size_t c = 0; c < 2; c++) {
                            const size_t i = 2 * rep * p + 2 * j + c;
                            ext[i] = std::max(-20.0f, std::min(20.0f, ext_c[2 * p + c] + comb[2 * p + c] - dil[i]));
                        }
            }
            if (last) {
                out.info_llr = std::move(app);
                for (float& l : out.info_llr) l *= llr_scale();
                if (!(o_.genie_fb && truth)) break;
            }
            for (size_t b = 0; b < Nblk; b++) {
                std::vector<float> blk(ext.begin() + b * Bsz, ext.begin() + (b + 1) * Bsz);
                auto e = il_.interleave_float(blk);
                std::copy(e.begin(), e.end(), ext_il.begin() + b * Bsz);
            }
            update_priors(ext_il);
            if (o_.genie_fb && truth) for (size_t n = 0; n < N_; n++) { sm_[n] = (*truth)[n]; sv_[n] = 0; }
        }
        out.soft.assign(Nblk * Bsz, 0);
        for (size_t i = 0; i < chan.size(); i++) {
            const float v = chan[i] * 8.0f;
            out.soft[i] = static_cast<soft_bit_t>(std::max(-127.0f, std::min(127.0f, v)));
        }
        out.noise_var = sigma2_;
        out.tap_power = pw_;
        out.frame_noise = fnoise_;
        out.frame_noise_fit = ffit_;
        return true;
    }

    // ---- block-incremental form -------------------------------------------------------------
    //
    // The same loop, one interleaver block at a time, for a receiver that hands each block to
    // the DTE as it is decoded (MIL-STD-188-110D A.5.1.2.8.2.2: "sent directly to the DTE as it is
    // decoded"; STANAG 4539 Annex B 4.5.5.1). Block n is decoded once its frames and the channel fit's
    // lookahead (half_win + 1 frames of the next block) have arrived. Its window holds half_win + 2
    // frames before the block, whose soft symbols are those the previous block's decode left, the
    // block, and the lookahead, whose data symbols are still unknown (the probes are known). The
    // passes run on the block's frames; the BCJR runs over the block with the previous block's last
    // coded-bit LLRs as its left guard, which the trellis crossing the block edge needs (the
    // whole-record BCJR reads the next block's too, which are not decoded yet). The guard is 48
    // trellis steps: 96 LLRs, times the mode's symbol repetition, whose copies are summed before
    // the decoder (Options::repeat_guard).
    //
    // Set once, from the first window: the tap span (choose_span over the frames the window holds,
    // not the first prefix_syms symbols) and the carrier offset. Re-estimated each block: the tap power
    // profile (from the previous block's, then refined) and the noise. The whole-record run fits all of
    // them over the whole record, so the two do not give the same soft bits; docs/m110a-mmse-stream.md.
    // Memory: the window, not the record.

    struct BlockOut {
        size_t index = 0;
        size_t frames = 0;                  // frames of the block present (fewer in the last)
        std::vector<cf> eq;                 // frames * (u + k) symbols, unit gain, 0 at a probe
        std::vector<soft_bit_t> soft;       // block_size bit LLRs, demap_frames order, +/-127
        std::vector<double> frame_noise;    // per frame, as Result::frame_noise
        std::vector<double> frame_noise_fit;    // per frame, as Result::frame_noise_fit
        // As Result::info_llr, of the trellis steps the last pass's BCJR ran over: info_guard steps
        // of the block before (its last ones, decoded again as this block's guard), then the
        // block's own. A step's LLR is whole when the BCJR ran on both sides of it: the block's
        // last steps have nothing after them here and are read again in the next block's guard,
        // whose first steps have nothing before them. Empty with symbol repetition.
        std::vector<float> info_llr;
        size_t info_guard = 0;
    };

    /// False where the block form does not apply: the interleaver block must be whole frames
    bool stream_supported() const {
        return supported() && bf_ >= o_.half_win + 2 && bf_ > 2 &&
               static_cast<size_t>(il_.block_size()) == static_cast<size_t>(bf_) * u_ * nbm_;
    }
    size_t stream_lookahead_frames() const { return static_cast<size_t>(o_.half_win) + 1; }

    void stream_begin() {
        sx_.clear(); sx_base_ = 0; sx_total_ = 0;
        sblock_ = 0; sinit_ = false; streaming_ = true; sw_ = 0; cfo_hz_ = 0;
        work_ = Work();
        cs_m_.clear(); cs_v_.clear(); guard_.clear();
    }

    /// Received data and probe symbols, from data symbol 0 (as run() takes them)
    void stream_push(const cf* x, size_t n) {
        for (size_t i = 0; i < n; i++) sx_.emplace_back(x[i].real(), x[i].imag());
        sx_total_ += n;
    }

    /// Frames held (a window's worth, not the record)
    size_t stream_held_symbols() const { return sx_.size(); }

    /// Trellis steps of the guard the last decoded block left for the next one's BCJR
    size_t stream_guard_steps() const {
        return guard_.size() / (2 * static_cast<size_t>(std::max(1, cfg_.symbol_repetition)));
    }

    /// Decode the next block if its window has arrived (eof: a whole block without its lookahead;
    /// partial_ok: and the last block, of the frames there are).
    bool stream_next(bool eof, bool partial_ok, BlockOut& out) {
        const size_t P = static_cast<size_t>(P_), bf = static_cast<size_t>(bf_);
        const size_t avail = sx_total_ / P;
        const size_t R = stream_lookahead_frames(), L = static_cast<size_t>(o_.half_win) + 2;
        const size_t fa = sblock_ * bf, fb_full = fa + bf;
        size_t fb;
        if (avail >= fb_full + R || (eof && avail >= fb_full)) fb = fb_full;
        else if (eof && partial_ok && avail > fa && avail >= 4) fb = avail;
        else return false;
        const size_t wf0 = fa > L ? fa - L : 0, wf1 = std::min(avail, fb + R);
        Nf_ = wf1 - wf0;
        N_ = Nf_ * P;
        n0_ = wf0 * P;
        f0_ = wf0;
        const size_t lfa = fa - wf0, lfb = fb - wf0;
        const size_t Bsz = static_cast<size_t>(il_.block_size());
        const size_t Dw = Nf_ * static_cast<size_t>(u_) * static_cast<size_t>(nbm_);
        if (!sinit_) {
            pre_ = o_.adapt ? o_.wide_pre : o_.pre;
            post_ = o_.adapt ? o_.wide_post : o_.post;
            T_ = pre_ + post_ + 1;
        }
        // received symbols of the window, the carrier offset taken out
        known_.assign(N_, 0);
        ks_.assign(N_, cd(0, 0));
        scr_.assign(N_, 0);
        r_.assign(N_, cd(0, 0));
        {
            DataScramblerFixed sc;
            for (size_t n = 0; n < N_; n++) {
                const size_t g = n0_ + n;
                r_[n] = sx_[g - sx_base_];
                if (sw_ != 0.0) r_[n] *= std::polar(1.0, -sw_ * double(g));
                scr_[n] = static_cast<uint8_t>(sc.at(static_cast<int>(g % 160)));
                const size_t pos = n % P, f = n / P;
                if (pos >= static_cast<size_t>(u_) && !block_boundary_probe(static_cast<int>(f0_ + f), bf_)) {
                    known_[n] = 1;
                    ks_[n] = pt(scr_[n]);
                }
            }
        }
        sm_.assign(N_, cd(0, 0));
        sv_.assign(N_, 1.0);
        for (size_t n = 0; n < N_; n++) if (known_[n]) { sm_[n] = ks_[n]; sv_[n] = 0.0; }
        // the frames before the block: what the previous block's decode left
        if (!cs_m_.empty()) {
            const size_t have = cs_m_.size();
            for (size_t i = 0; i < lfa * P && i < have; i++) {
                const size_t n = lfa * P - 1 - i;
                sm_[n] = cs_m_[have - 1 - i];
                sv_[n] = cs_v_[have - 1 - i];
            }
        }
        {
            double pr = 0;
            for (size_t n = 0; n < N_; n++) pr += std::norm(r_[n]);
            rxpow_ = pr / N_;
        }
        if (!sinit_) {
            pw_.assign(T_, rxpow_ / T_);
            sigma2_ = 0.02 * rxpow_;
            sigma2_fit_ = sigma2_;
            cfo_hz_ = 0;
            sw_ = 0;
            if (o_.adapt) {
                choose_span();
                ensure_span(o_.stream_min_pre, o_.stream_min_post);
            }
            if (o_.derotate) derotate_passes();
            sinit_ = true;
        }
        hf_.assign(Nf_, std::vector<cd>(T_));
        std::vector<float> chan(Dw, 0.0f), ext_il(Dw, 0.0f);
        std::vector<cf> eqw(N_, cf(0, 0));
        const size_t fa1 = lfa > 0 ? lfa - 1 : 0, fb1 = std::min(Nf_, lfb + 1);
        const size_t na = lfa * P, nb = lfb * P;
        const size_t per = static_cast<size_t>(u_) * static_cast<size_t>(nbm_);
        const size_t rep = static_cast<size_t>(std::max(1, cfg_.symbol_repetition));
        // coded-bit LLRs taken before the repeats are combined: 48 trellis steps after it
        // (detail::bcjr's guard). A multiple of 2 * rep, so the pairs stay aligned.
        const size_t guard_len = 96 * (o_.repeat_guard ? rep : 1);
        std::vector<float> dil;
        for (int it = 0; it < o_.iterations; it++) {
            fit_channel(fa1, fb1);
            if (it == 0) {
                const int passes = sblock_ > 0 ? std::min(o_.profile_passes, o_.stream_profile_passes)
                                               : o_.profile_passes;
                for (int p = 0; p < passes; p++) {
                    update_noise(na, nb);
                    update_profile(lfa, lfb);
                    fit_channel(fa1, fb1);
                }
            }
            update_noise(na, nb);
            fit_pass_ = it + 1 == o_.iterations;
            equalise(chan, eqw, lfa, lfb);
            std::vector<float> blk(Bsz, 0.0f);
            std::copy(chan.begin() + lfa * per, chan.begin() + lfb * per, blk.begin());
            dil = il_.deinterleave_float(blk);
            std::vector<float> in;
            in.reserve(guard_.size() + dil.size());
            in.insert(in.end(), guard_.begin(), guard_.end());
            in.insert(in.end(), dil.begin(), dil.end());
            std::vector<float> ext;
            if (rep == 1) {
                const bool last_pass = it + 1 == o_.iterations;
                detail::bcjr(in, ext, last_pass ? &out.info_llr : nullptr);
                work_.decode += bcjr_work(in.size());
                if (last_pass) {
                    out.info_guard = guard_.size() / 2;
                    for (float& l : out.info_llr) l *= llr_scale();
                }
            } else {
                // as run(): the repeats of a coded bit pair are summed for the decoder
                const size_t npair = in.size() / (2 * rep);
                std::vector<float> comb(2 * npair, 0.0f), ext_c;
                for (size_t p = 0; p < npair; p++)
                    for (size_t j = 0; j < rep; j++)
                        for (size_t c = 0; c < 2; c++) comb[2 * p + c] += in[2 * rep * p + 2 * j + c];
                detail::bcjr(comb, ext_c, nullptr);
                work_.decode += bcjr_work(comb.size());
                ext.assign(in.size(), 0.0f);
                for (size_t p = 0; p < npair; p++)
                    for (size_t j = 0; j < rep; j++)
                        for (size_t c = 0; c < 2; c++) {
                            const size_t i = 2 * rep * p + 2 * j + c;
                            ext[i] = std::max(-20.0f, std::min(20.0f, ext_c[2 * p + c] + comb[2 * p + c] - in[i]));
                        }
            }
            std::vector<float> eb(ext.begin() + guard_.size(), ext.end());
            auto e = il_.interleave_float(eb);
            std::copy(e.begin(), e.begin() + (lfb - lfa) * per, ext_il.begin() + lfa * per);
            update_priors(ext_il, lfa, lfb);
        }
        out.index = sblock_;
        out.frames = fb - fa;
        out.eq.assign(eqw.begin() + na, eqw.begin() + nb);
        out.soft.assign(Bsz, 0);
        for (size_t i = 0; i < (lfb - lfa) * per; i++) {
            const float v = chan[lfa * per + i] * 8.0f;
            out.soft[i] = static_cast<soft_bit_t>(std::max(-127.0f, std::min(127.0f, v)));
        }
        out.frame_noise.assign(fnoise_.begin() + lfa, fnoise_.begin() + lfb);
        out.frame_noise_fit.assign(ffit_.begin() + lfa, ffit_.begin() + lfb);
        // what the next block needs of this one
        guard_.assign(dil.end() - std::min(guard_len, dil.size()), dil.end());
        const size_t keep = std::min(L, lfb - lfa);
        cs_m_.assign(sm_.begin() + (lfb - keep) * P, sm_.begin() + lfb * P);
        cs_v_.assign(sv_.begin() + (lfb - keep) * P, sv_.begin() + lfb * P);
        sblock_++;
        work_.blocks++;
        const size_t next0 = (sblock_ * bf > L ? sblock_ * bf - L : 0) * P;
        if (next0 > sx_base_) {
            sx_.erase(sx_.begin(), sx_.begin() + static_cast<long>(std::min(next0 - sx_base_, sx_.size())));
            sx_base_ = next0;
        }
        return true;
    }

    int taps() const { return T_; }
    /// Taps before and after the cursor of the span in use
    int taps_before() const { return pre_; }
    int taps_after() const { return post_; }
    /// Equalise and decode passes of a record or block (Options::iterations)
    int passes() const { return o_.iterations; }
    /// The work since construction (run) or stream_begin
    const Work& work() const { return work_; }
    const std::vector<std::vector<cd>>& frame_taps() const { return hf_; }

private:
    ModeConfig cfg_;
    MultiModeInterleaver il_;
    Options o_;
    int bf_;
    int u_ = 0, k_ = 0, P_ = 0, nbm_ = 1, pre_ = 0, post_ = 0, T_ = 0;
    size_t Nf_ = 0, N_ = 0;
    size_t n0_ = 0, f0_ = 0;              // of a window of a stream: its first symbol and frame in the record
    double sw_ = 0;                       // the carrier offset taken out, rad per symbol
    std::vector<detail::Cand> cand_;
    std::vector<uint8_t> known_;          // known probe symbol
    std::vector<cd> ks_;                  // its value
    std::vector<uint8_t> scr_;            // scrambler value per symbol
    std::vector<cd> r_;                   // received
    std::vector<cd> sm_;                  // soft symbol mean
    std::vector<double> sv_;              // soft symbol variance
    std::vector<std::vector<cd>> hf_;     // channel taps per frame centre
    std::vector<cd> sx_;                  // stream: received symbols from sx_base_
    size_t sx_base_ = 0, sx_total_ = 0, sblock_ = 0;
    bool sinit_ = false;
    bool streaming_ = false;              // stream_begin was called: the block-incremental form
    std::vector<cd> cs_m_;                // stream: soft symbols of the frames before the next block
    std::vector<double> cs_v_;
    std::vector<float> guard_;            // stream: the last block's last deinterleaved LLRs
    std::vector<double> pw_;              // mean tap power
    double sigma2_ = 0.1;
    double sigma2_fit_ = 0.1;             // the residual of the fit, before sigma2_'s bounds
    double rxpow_ = 1.0;
    const std::vector<cf>* truth_ = nullptr;
    Work work_;

    /// Branch products of one BCJR over n coded-bit LLRs: forward, backward and output sweeps
    static uint64_t bcjr_work(size_t n) { return static_cast<uint64_t>(n / 2) * 64 * 2 * 3; }

    static cd pt(int idx) {
        const double a = idx * M_PI / 4.0;
        return cd(std::cos(a), std::sin(a));
    }

    void setup(const std::vector<cf>& rx, const std::vector<cf>* truth) {
        truth_ = truth;
        DataScramblerFixed sc;
        known_.assign(N_, 0);
        ks_.assign(N_, cd(0, 0));
        scr_.assign(N_, 0);
        r_.assign(N_, cd(0, 0));
        for (size_t n = 0; n < N_; n++) {
            r_[n] = cd(rx[n].real(), rx[n].imag());
            scr_[n] = static_cast<uint8_t>(sc.at(static_cast<int>((n0_ + n) % 160)));
            const size_t pos = n % P_, f = n / P_;
            if (pos >= static_cast<size_t>(u_) && !block_boundary_probe(static_cast<int>(f0_ + f), bf_)) {
                known_[n] = 1;
                ks_[n] = pt(scr_[n]);
            }
        }
    }

    /// Two passes: a coarse fit, the mean rotation of the taps from frame to frame, and the record
    /// turned back by it. sw_ is the total, rad per symbol.
    void derotate_passes() {
        for (int pass = 0; pass < 2; pass++) {
            const int hw = o_.half_win;
            const bool lin = o_.linear;
            o_.half_win = 1;
            o_.linear = false;
            fit_channel();
            if (pass == 0) { update_profile(); fit_channel(); }
            o_.half_win = hw;
            o_.linear = lin;
            // mean rotation of the taps from frame to frame two apart, power weighted
            cd acc = 0;
            for (size_t f = 0; f + 2 < Nf_; f++)
                for (int k = 0; k < T_; k++) acc += std::conj(hf_[f][k]) * hf_[f + 2][k];
            const double w = std::arg(acc) / (2.0 * P_);   // rad per symbol
            for (size_t n = 0; n < N_; n++) r_[n] *= std::polar(1.0, -w * double(n));
            cfo_hz_ += w * 2400.0 / (2.0 * M_PI);
            sw_ += w;
        }
    }

    void set_genie() {
        for (size_t n = 0; n < N_; n++) {
            sm_[n] = cd((*truth_)[n].real(), (*truth_)[n].imag());
            sv_[n] = 0.0;
        }
    }

    // ---- channel fit -------------------------------------------------------------------
    // Row n: r[n] = sum_k hf[k] * s[n - (k - pre)],  k = 0..T-1.
    // Each frame's rows are summed into moments (about the frame centre, tau in frames); a
    // window of frames is then solved for the taps at its centre frame and their slope.
    struct Moments {
        std::vector<cd> M0, M1, M2, b0, b1;
    };

    /// The sums are Hermitian: the lower triangle (b <= a) is summed and M0 and M1 mirrored, M2 is
    /// read in its lower triangle only (fit_channel).
    void frame_moments(size_t f, Moments& m, bool lin) {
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
        uint64_t terms = 0;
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
            const size_t nnz = nz.size();
            size_t upto = 0;   // of nz, those at or below a
            for (int a = 0; a < T; a++) {
                while (upto < nnz && nz[upto] <= a) upto++;
                if (x[a] != cd(0, 0)) {
                    const cd xa = std::conj(x[a]) * w;
                    const cd xr = xa * r_[n];
                    m.b0[a] += xr;
                    if (lin) m.b1[a] += xr * tau;
                    const double xar = xa.real(), xai = xa.imag();
                    cd* r0 = &m.M0[a * T];
                    if (lin) {
                        cd* r1 = &m.M1[a * T];
                        cd* r2 = &m.M2[a * T];
                        for (size_t i = 0; i < upto; i++) {
                            const int b = nz[i];
                            const double tr = xar * x[b].real() - xai * x[b].imag();
                            const double ti = xar * x[b].imag() + xai * x[b].real();
                            const double ur = tr * tau, ui = ti * tau;
                            r0[b] += cd(tr, ti);
                            r1[b] += cd(ur, ui);
                            r2[b] += cd(ur * tau, ui * tau);
                        }
                        terms += 3 * upto;
                    } else {
                        for (size_t i = 0; i < upto; i++) {
                            const int b = nz[i];
                            r0[b] += cd(xar * x[b].real() - xai * x[b].imag(), xar * x[b].imag() + xai * x[b].real());
                        }
                        terms += upto;
                    }
                }
                const double dv = w * vv[a];
                m.M0[a * T + a] += dv;
                if (lin) { m.M1[a * T + a] += dv * tau; m.M2[a * T + a] += dv * tau * tau; }
            }
        }
        for (int a = 0; a < T; a++)
            for (int b = 0; b < a; b++) {
                m.M0[b * T + a] = std::conj(m.M0[a * T + b]);
                if (lin) m.M1[b * T + a] = std::conj(m.M1[a * T + b]);
            }
        work_.moments += terms + static_cast<uint64_t>(P) * T;
    }

    /// Fit frames [fa, fb) (the window reaches beyond them where the record does). step: every
    /// step-th frame from fa and the last; the frames between take the line through their neighbours.
    void fit_channel(size_t fa = 0, size_t fb = 0, size_t step = 1) {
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
            if ((f0 - fa) % step != 0 && f0 + 1 != fb) continue;
            std::fill(A.begin(), A.end(), cd(0, 0));
            std::fill(bb.begin(), bb.end(), cd(0, 0));
            const long lo = std::max<long>(0, long(f0) - W), hi = std::min<long>(long(Nf_) - 1, long(f0) + W);
            for (long f = lo; f <= hi; f++) {
                const size_t slot = static_cast<size_t>(f) % ring;
                if (have[slot] != f) { frame_moments(static_cast<size_t>(f), mo[slot], lin); have[slot] = f; }
                const Moments& m = mo[slot];
                const double d = double(f - long(f0));
                const double om = 1.0 - std::fabs(d) / (W + 1.0);
                // A is Hermitian and solved from its lower triangle: the two diagonal blocks' lower
                // triangles, and the whole of the block below the diagonal
                for (int a = 0; a < T; a++) {
                    const cd* p0 = &m.M0[a * T];
                    cd* a00 = &A[a * NT];
                    if (lin) {
                        const cd* p1 = &m.M1[a * T];
                        const cd* p2 = &m.M2[a * T];
                        cd* a10 = &A[(T + a) * NT];
                        cd* a11 = a10 + T;
                        for (int b = 0; b <= a; b++) {
                            a00[b] += om * p0[b];
                            a11[b] += om * (p2[b] + 2.0 * d * p1[b] + d * d * p0[b]);
                        }
                        for (int b = 0; b < T; b++) a10[b] += om * (p1[b] + d * p0[b]);
                    } else {
                        for (int b = 0; b <= a; b++) a00[b] += om * p0[b];
                    }
                    bb[a] += om * m.b0[a];
                    if (lin) bb[T + a] += om * (m.b1[a] + d * m.b0[a]);
                }
                work_.assemble += static_cast<uint64_t>(T) * (T + 1) / 2 * (lin ? 2 : 1) + (lin ? static_cast<uint64_t>(T) * T : 0);
            }
            // prior: tap k ~ CN(0, pw_k); its slope per frame ~ CN(0, pw_k slope_std^2)
            for (int a = 0; a < T; a++) {
                A[a * NT + a] += 1.0 / pw_[a];
                if (lin) A[(T + a) * NT + T + a] += 1.0 / (pw_[a] * o_.slope_std * o_.slope_std);
            }
            work_.solve += chol_work(NT);
            if (!chol_solve(A, bb, NT, sol)) continue;
            for (int a = 0; a < T; a++) hf_[f0][a] = sol[a];
        }
        for (size_t f0 = fa; step > 1 && f0 < fb; f0++) {
            if ((f0 - fa) % step == 0 || f0 + 1 == fb) continue;
            const size_t lo = f0 - (f0 - fa) % step, hi = std::min(lo + step, fb - 1);
            const double al = double(f0 - lo) / double(hi - lo);
            for (int a = 0; a < T; a++) hf_[f0][a] = hf_[lo][a] * (1 - al) + hf_[hi][a] * al;
        }
    }

    // Fit the first frames over a wide span and keep the span that holds the taps with power.
    void choose_span() {
        const size_t fb = std::min(Nf_, static_cast<size_t>(o_.prefix_syms / P_ + 1));
        hf_.assign(Nf_, std::vector<cd>(T_));
        // the block-incremental form's first window is short: every frame
        const size_t step = streaming_ ? 1 : static_cast<size_t>(std::max(1, o_.span_step));
        fit_channel(0, fb, step);
        for (int p = 0; p < o_.profile_passes; p++) {
            update_noise(0, fb * P_);
            update_profile(0, fb);
            fit_channel(0, fb, step);
        }
        update_profile(0, fb);
        double tot = 0;
        for (double p : pw_) tot += p;
        int kmin = T_, kmax = -1;
        for (int k = 0; k < T_; k++)
            if (pw_[k] >= o_.span_floor * tot) { kmin = std::min(kmin, k); kmax = std::max(kmax, k); }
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

    /// Widen the span to at least pre taps before the cursor and post after, the new taps at the
    /// floor of the power profile
    void ensure_span(int pre, int post) {
        const int npre = std::max(pre_, pre), npost = std::max(post_, post);
        if (npre == pre_ && npost == post_) return;
        double tot = 0;
        for (double p : pw_) tot += p;
        std::vector<double> npw(npre + npost + 1, o_.span_floor * tot + 1e-9);
        for (int k = 0; k < T_; k++) npw[k + (npre - pre_)] = pw_[k];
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
        if (cnt > 100) {
            sigma2_fit_ = acc / cnt;
            sigma2_ = std::max(0.002 * rxpow_, std::min(0.2 * rxpow_, sigma2_fit_));
        }
    }

    /// The noise on the filter's diagonal over the residual of the fit, at most 1 (Result::info_llr)
    float llr_scale() const {
        const double filt = o_.noise_scale * sigma2_;
        return sigma2_fit_ > filt ? static_cast<float>(filt / sigma2_fit_) : 1.0f;
    }

    cd interp_tap(size_t n, int k) const {
        const double cen = (P_ - 1) * 0.5;
        const double pos = (double(n) - cen) / P_;   // frame coordinate of n relative to centre of frame 0
        long f0 = static_cast<long>(std::floor(pos));
        if (f0 < 0) return hf_[0][k];
        if (f0 >= long(Nf_) - 1) return hf_[Nf_ - 1][k];
        const double a = pos - f0;
        return hf_[f0][k] * (1 - a) + hf_[f0 + 1][k] * a;
    }

    // ---- equaliser ---------------------------------------------------------------------
    // Symbol n is read from the rows r[m] = sum_k h_k(m) s[m - (k - pre)] + noise that hold it and e1
    // before, e2 after: the MMSE estimate given the other symbols' soft means and variances, its
    // own prior left out (unit variance, zero mean).
    void equalise(std::vector<float>& chan, std::vector<cf>& eq, size_t fa = 0, size_t fb = 0) {
        if (fb == 0 || fb > Nf_) fb = Nf_;
        std::fill(chan.begin(), chan.end(), 0.0f);
        mu_sum_ = 0;
        mu_cnt_ = 0;
        fnoise_.assign(Nf_, 0.0);
        ffit_.assign(Nf_, 0.0);
        // the noise the fit measured over the noise on the filter's diagonal (Result::frame_noise_fit)
        excess_ = std::max(0.0, sigma2_fit_ - o_.noise_scale * sigma2_);
        if (o_.block_filter) {
            for (size_t f = fa; f < fb; f += FILTER_SPAN_FRAMES)
                filter_span(chan, eq, f, std::min(fb, f + FILTER_SPAN_FRAMES));
        } else {
            filter_each(chan, eq, fa, fb);
        }
        mu_mean_ = mu_cnt_ ? mu_sum_ / mu_cnt_ : 0;
    }

    /// Frames one banded factor covers (filter_span): the factor's memory is its rows times the taps
    static constexpr size_t FILTER_SPAN_FRAMES = 36;

    /// Data symbol n equalised to zn with gain mu, by a filter whose taps' summed squares over the
    /// squared gain are w2: its output, the frame's noise and its bit LLRs
    void emit(size_t n, cd zn, double mu, double w2, std::vector<float>& chan, std::vector<cf>& eq) {
        eq[n] = cf(float(zn.real()), float(zn.imag()));
        mu_sum_ += mu; mu_cnt_ += 1;
        const size_t pos = n % P_;
        const double var = std::max(1e-3, (1.0 - mu) / mu);
        fnoise_[n / P_] += var / double(u_);
        ffit_[n / P_] += (var + excess_ * w2) / double(u_);
        const size_t d = (n / P_) * u_ + pos;
        const int sc = scr_[n];
        double lp[8];
        const int nc = static_cast<int>(cand_.size());
        for (int c = 0; c < nc; c++) {
            const cd s = pt((cand_[c].m + sc) & 7);
            lp[c] = -std::norm(zn - s) / var;
        }
        for (int j = 0; j < nbm_; j++) {
            double l0 = -1e300, l1 = -1e300;
            for (int c = 0; c < nc; c++) (cand_[c].bit[j] ? l1 : l0) = detail::lse2(cand_[c].bit[j] ? l1 : l0, lp[c]);
            double L = l0 - l1;
            L = std::max(-30.0, std::min(30.0, L));
            chan[d * nbm_ + j] = float(L);
        }
    }

    /// One filter per symbol (Options::block_filter off): the covariance of the taps + e1 + e2 rows
    /// around the symbol, with the taps of the symbol's time on every row, built and factored anew.
    void filter_each(std::vector<float>& chan, std::vector<cf>& eq, size_t fa, size_t fb) {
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
        // per symbol: the rows' means, the lag products, the covariance's lower triangle, its solution
        uint64_t per = static_cast<uint64_t>(Nw) * T + static_cast<uint64_t>(T) * (T + 1) / 2 + chol_work(Nw);
        for (int i = 0; i < Nw; i++)
            for (int i2 = 0; i2 <= i; i2++) if (i - i2 < T) per += static_cast<uint64_t>(T - (i - i2));
        for (size_t n = fa * P_; n < fb * P_; n++) {
            // A probe symbol is known: nothing is decided or scored there, so it is not equalised
            if (n % P_ >= size_t(u_)) continue;
            work_.filter += per;
            for (int t = 0; t < T; t++) g[t] = interp_tap(n, T - 1 - t);   // g[t] = h_{Q-t}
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
            // g[t] conj(g[t + dd]), the same product for every row of R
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
                    if (i == i2) acc += o_.noise_scale * sigma2_;
                    R[i * Nw + i2] = acc;   // the lower triangle, which chol_solve reads
                }
            }
            if (!chol_solve(R, hc, Nw, x)) {
                eq[n] = cf(0, 0);
                fnoise_[n / P_] += 1.0 / double(u_);
                ffit_[n / P_] += 1.0 / double(u_);
                continue;
            }
            cd mu_c = 0, z = 0;
            double xx = 0;
            for (int i = 0; i < Nw; i++) {
                mu_c += std::conj(hc[i]) * x[i];
                z += std::conj(x[i]) * y[i];
                xx += std::norm(x[i]);
            }
            double mu = mu_c.real();
            mu = std::max(1e-4, std::min(1.0 - 1e-6, mu));
            emit(n, z / mu, mu, xx / (mu * mu), chan, eq);
        }
    }

    /// One factor for the frames [fa, fb) (Options::block_filter). The rows from pre + e1 before
    /// the span's first symbol to post + e2 after its last have the covariance
    ///   G = H Lam H^H + sigma2 I,   y = r - H mean,
    /// row m with the taps of time m, Lam and mean the symbols' soft variances and means. G has
    /// taps - 1 rows either side of the diagonal and is factored once, G = L L^H, in band storage.
    /// Symbol n with channel column h over its taps' rows, read from the rows from the span's first
    /// to post + e2 after it (a leading block of G, whose factor is the leading block of L):
    ///   w = L^-1 h,   a = |w|^2 = h^H G^-1 h,   b = w^H L^-1 y = h^H G^-1 y.
    /// G holds the symbol's own prior (variance v, mean in y); it is taken out in closed form
    /// (G + (1 - v) h h^H, y + h mean): gain mu = a / (1 + (1 - v) a), output z / mu = b / a + mean.
    /// The span's first symbol reads the rows filter_each reads; each later one reads those and the
    /// rows back to the span's first. A row before the record's first or after its last is, as in
    /// filter_each, a row that received nothing (r = 0, y = 0) with the taps of the nearest frame.
    void filter_span(std::vector<float>& chan, std::vector<cf>& eq, size_t fa, size_t fb) {
        const long T = T_;
        const long ra = long(fa * P_) - pre_ - o_.e1;
        const long rb = long(fb * P_) + post_ + o_.e2;
        const long rows = rb - ra;
        std::vector<cd>& H = fs_h_;
        std::vector<cd>& G = fs_g_;
        std::vector<cd>& y = fs_y_;
        std::vector<cd>& w = fs_w_;
        H.resize(static_cast<size_t>(rows * T));
        G.assign(static_cast<size_t>(rows * T), cd(0, 0));   // G[m * T + d] = G(m, m - d)
        y.assign(static_cast<size_t>(rows), cd(0, 0));
        w.resize(static_cast<size_t>(rows));
        std::vector<cd> v(static_cast<size_t>(T));
        for (long m = 0; m < rows; m++)
            for (long k = 0; k < T; k++) H[m * T + k] = interp_tap(size_t(std::max<long>(0, ra + m)), int(k));
        uint64_t work = 0;
        // symbol c is on row c - pre + j with tap j
        for (long c = ra - post_; c < rb + pre_; c++) {
            if (c < 0 || c >= long(N_)) continue;
            const double lam = sv_[c];
            const cd mean = sm_[c];
            if (lam == 0.0 && mean == cd(0, 0)) continue;
            const long m0 = c - pre_ - ra;
            const long ja = std::max<long>(0, -m0), jb = std::min<long>(T, rows - m0);
            for (long j = ja; j < jb; j++) v[j] = H[(m0 + j) * T + j];
            if (mean != cd(0, 0)) {
                for (long j = ja; j < jb; j++) y[m0 + j] -= v[j] * mean;
                work += static_cast<uint64_t>(jb - ja);
            }
            if (lam == 0.0) continue;
            for (long j1 = ja; j1 < jb; j1++) {
                const double ar = lam * v[j1].real(), ai = lam * v[j1].imag();
                cd* row = &G[(m0 + j1) * T];
                for (long j2 = ja; j2 <= j1; j2++)
                    row[j1 - j2] += cd(ar * v[j2].real() + ai * v[j2].imag(), ai * v[j2].real() - ar * v[j2].imag());
            }
            work += static_cast<uint64_t>((jb - ja) * (jb - ja + 1) / 2);
        }
        const double noise = o_.noise_scale * sigma2_;
        for (long m = 0; m < rows; m++) {
            const long g = ra + m;
            if (g < 0 || g >= long(N_)) y[m] = 0;
            else y[m] += r_[g];
            G[m * T] += noise;
        }
        // Cholesky in the band: row i holds L(i, j) for j from i - T + 1 to i
        bool ok = true;
        double* g = reinterpret_cast<double*>(G.data());   // (re, im) pairs
        for (long i = 0; i < rows && ok; i++) {
            const long jlo = std::max<long>(0, i - T + 1);
            double* ri = &g[2 * (i * T)];
            for (long j = jlo; j <= i; j++) {
                const double* rj = &g[2 * (j * T)];
                double sr = ri[2 * (i - j)], si = ri[2 * (i - j) + 1];
                for (long k = jlo; k < j; k++) {   // L(i,k) conj(L(j,k))
                    const double ar = ri[2 * (i - k)], ai = ri[2 * (i - k) + 1];
                    const double br = rj[2 * (j - k)], bi = rj[2 * (j - k) + 1];
                    sr -= ar * br + ai * bi;
                    si -= ai * br - ar * bi;
                }
                if (j == i) {
                    if (sr <= 1e-12) { ok = false; break; }
                    ri[0] = std::sqrt(sr);
                    ri[1] = 0;
                } else {
                    const double d = rj[0];
                    ri[2 * (i - j)] = sr / d;
                    ri[2 * (i - j) + 1] = si / d;
                }
            }
            work += static_cast<uint64_t>((i - jlo + 1) * (i - jlo + 2) / 2);
        }
        // L^-1 y, in y
        double* yy = reinterpret_cast<double*>(y.data());
        if (ok) for (long i = 0; i < rows; i++) {
            const long klo = std::max<long>(0, i - T + 1);
            const double* ri = &g[2 * (i * T)];
            double sr = yy[2 * i], si = yy[2 * i + 1];
            for (long k = klo; k < i; k++) {
                const double lr = ri[2 * (i - k)], li = ri[2 * (i - k) + 1];
                sr -= lr * yy[2 * k] - li * yy[2 * k + 1];
                si -= lr * yy[2 * k + 1] + li * yy[2 * k];
            }
            yy[2 * i] = sr / ri[0];
            yy[2 * i + 1] = si / ri[0];
            work += static_cast<uint64_t>(i - klo + 1);
        }
        double* ww = reinterpret_cast<double*>(w.data());
        fs_x_.resize(static_cast<size_t>(2 * (T + o_.e2 + FIT_BACK_ROWS)));
        double* xb = fs_x_.data();
        for (size_t n = fa * P_; n < fb * P_; n++) {
            // A probe symbol is known: nothing is decided or scored there, so it is not equalised
            if (n % P_ >= size_t(u_)) continue;
            if (!ok) {
                eq[n] = cf(0, 0);
                fnoise_[n / P_] += 1.0 / double(u_);
                ffit_[n / P_] += 1.0 / double(u_);
                continue;
            }
            const long c = long(n);
            const long s0 = c - pre_ - ra;               // first row holding the symbol
            const long s1 = c + post_ - ra;              // last one
            const long e = c + post_ + o_.e2 - ra;       // last row read
            double a = 0, br = 0, bi = 0;
            for (long m = s0; m <= e; m++) {
                double sr = 0, si = 0;
                if (m <= s1) {
                    const cd h = H[m * T + (m + ra - c + pre_)];
                    sr = h.real();
                    si = h.imag();
                }
                const double* rm = &g[2 * (m * T)];
                for (long k = std::max(s0, m - T + 1); k < m; k++) {
                    const double lr = rm[2 * (m - k)], li = rm[2 * (m - k) + 1];
                    sr -= lr * ww[2 * k] - li * ww[2 * k + 1];
                    si -= lr * ww[2 * k + 1] + li * ww[2 * k];
                }
                sr /= rm[0];
                si /= rm[0];
                ww[2 * m] = sr;
                ww[2 * m + 1] = si;
                a += sr * sr + si * si;
                br += sr * yy[2 * m] + si * yy[2 * m + 1];       // conj(w) y
                bi += sr * yy[2 * m + 1] - si * yy[2 * m];
                work += static_cast<uint64_t>(m - std::max(s0, m - T + 1) + 2);
            }
            if (a <= 1e-300) {
                eq[n] = cf(0, 0);
                fnoise_[n / P_] += 1.0 / double(u_);
                ffit_[n / P_] += 1.0 / double(u_);
                continue;
            }
            // The filter's taps are x = L^-H w over the rows read, and the output's are x / a. Their
            // summed squares are wanted only where the fit measured more noise than the diagonal
            // holds, and on the pass whose noise is reported (Result::frame_noise_fit). x is solved
            // back from the last row read to FIT_BACK_ROWS before the symbol's first: before that
            // it has died away (600S, 1200S and 2400S in white noise from -2 to 8.5 dB: the sum
            // is short of the whole by at most 5e-4 of itself with no row before, 1.5e-7 with 16).
            double x2 = 0;
            if (fit_pass_ && excess_ > 0) {
                const long lo = std::max<long>(0, s0 - FIT_BACK_ROWS);
                for (long i = e; i >= lo; i--) {
                    double sr = i >= s0 ? ww[2 * i] : 0.0, si = i >= s0 ? ww[2 * i + 1] : 0.0;
                    const long kh = std::min(e, i + T - 1);
                    for (long k = i + 1; k <= kh; k++) {   // conj(L(k,i)) x(k)
                        const double lr = g[2 * (k * T + (k - i))], li = g[2 * (k * T + (k - i)) + 1];
                        sr -= lr * xb[2 * (k - lo)] + li * xb[2 * (k - lo) + 1];
                        si -= lr * xb[2 * (k - lo) + 1] - li * xb[2 * (k - lo)];
                    }
                    sr /= g[2 * (i * T)];
                    si /= g[2 * (i * T)];
                    xb[2 * (i - lo)] = sr;
                    xb[2 * (i - lo) + 1] = si;
                    x2 += sr * sr + si * si;
                    work += static_cast<uint64_t>(kh - i + 1);
                }
            }
            double mu = a / (1.0 + (1.0 - sv_[n]) * a);
            mu = std::max(1e-4, std::min(1.0 - 1e-6, mu));
            emit(n, cd(br / a, bi / a) + sm_[n], mu, x2 / (a * a), chan, eq);
        }
        work_.filter += work;
    }
    /// Rows before a symbol's first over which filter_span solves its filter's taps back
    static constexpr long FIT_BACK_ROWS = 32;
    double mu_sum_ = 0, mu_cnt_ = 0;
    double excess_ = 0;                   // the fit's noise over the diagonal's, this pass
    bool fit_pass_ = true;                // this pass's frame noise is the one reported
    std::vector<cd> fs_h_, fs_g_, fs_y_, fs_w_;   // filter_span's work arrays
    std::vector<double> fs_x_;
public:
    double mu_mean_ = 0;
    std::vector<double> fnoise_;
    std::vector<double> ffit_;
    double cfo_hz_ = 0;
private:

    void update_priors(const std::vector<float>& ext_il, size_t fa = 0, size_t fb = 0) {
        if (fb == 0 || fb > Nf_) fb = Nf_;
        const int nc = static_cast<int>(cand_.size());
        for (size_t n = fa * P_; n < fb * P_; n++) {
            const size_t pos = n % P_;
            if (pos >= size_t(u_)) continue;
            const size_t d = (n / P_) * u_ + pos;
            const int sc = scr_[n];
            double pr[8], tot = 0;
            for (int c = 0; c < nc; c++) {
                double p = 1;
                for (int j = 0; j < nbm_; j++) {
                    const double L = ext_il[d * nbm_ + j];
                    const double p0 = 1.0 / (1.0 + std::exp(-L));
                    p *= cand_[c].bit[j] ? (1.0 - p0) : p0;
                }
                pr[c] = p; tot += p;
            }
            cd m = 0;
            for (int c = 0; c < nc; c++) m += (pr[c] / tot) * pt((cand_[c].m + sc) & 7);
            sm_[n] = m;
            sv_[n] = std::max(0.0, 1.0 - std::norm(m));
        }
    }

    // ---- linear algebra ----------------------------------------------------------------
    /// Solve A x = b for the Hermitian positive definite A, of which the lower triangle is read
    /// and overwritten with its Cholesky factor. Column by column, each column's products taken
    /// out of the columns after it as soon as it is known: every element receives the terms of
    /// s = A(i,j) - sum_k L(i,k) conj(L(j,k)) one by one in the order of k, written on the real and
    /// imaginary parts.
    static bool chol_solve(std::vector<cd>& A, const std::vector<cd>& b, int n, std::vector<cd>& x) {
        double* a = reinterpret_cast<double*>(A.data());   // (re, im) pairs, [complex.numbers.general]
        const size_t N = static_cast<size_t>(n);
        std::vector<double> col(2 * N);
        for (size_t j = 0; j < N; j++) {
            double d = a[2 * (j * N + j)];
            if (d <= 1e-12) return false;
            d = std::sqrt(d);
            a[2 * (j * N + j)] = d;
            a[2 * (j * N + j) + 1] = 0;
            for (size_t i = j + 1; i < N; i++) {
                double* e = &a[2 * (i * N + j)];
                e[0] /= d;
                e[1] /= d;
                col[2 * i] = e[0];
                col[2 * i + 1] = e[1];
            }
            for (size_t i = j + 1; i < N; i++) {
                const double lr = col[2 * i], li = col[2 * i + 1];
                double* row = &a[2 * (i * N)];
                for (size_t k = j + 1; k < i; k++) {
                    row[2 * k] -= lr * col[2 * k] + li * col[2 * k + 1];
                    row[2 * k + 1] -= li * col[2 * k] - lr * col[2 * k + 1];
                }
                row[2 * i] -= lr * lr + li * li;
            }
        }
        x.assign(N, 0);
        double* xx = reinterpret_cast<double*>(x.data());
        const double* bb = reinterpret_cast<const double*>(b.data());
        for (size_t i = 0; i < N; i++) {
            double sr = bb[2 * i], si = bb[2 * i + 1];
            const double* row = &a[2 * (i * N)];
            for (size_t k = 0; k < i; k++) {
                sr -= row[2 * k] * xx[2 * k] - row[2 * k + 1] * xx[2 * k + 1];
                si -= row[2 * k] * xx[2 * k + 1] + row[2 * k + 1] * xx[2 * k];
            }
            xx[2 * i] = sr / row[2 * i];
            xx[2 * i + 1] = si / row[2 * i];
        }
        for (size_t i = N; i-- > 0;) {
            double sr = xx[2 * i], si = xx[2 * i + 1];
            for (size_t k = i + 1; k < N; k++) {
                const double lr = a[2 * (k * N + i)], li = a[2 * (k * N + i) + 1];   // conj(L(k,i)) x(k)
                sr -= lr * xx[2 * k] + li * xx[2 * k + 1];
                si -= lr * xx[2 * k + 1] - li * xx[2 * k];
            }
            const double dd = a[2 * (i * N + i)];
            xx[2 * i] = sr / dd;
            xx[2 * i + 1] = si / dd;
        }
        return true;
    }

    /// Multiply-adds of chol_solve: the factor and the two substitutions
    static uint64_t chol_work(int n) {
        const uint64_t N = static_cast<uint64_t>(n);
        return N * (N + 1) * (N + 2) / 6 + N * N;
    }
};

}  // namespace mmse
}  // namespace m110a

#endif

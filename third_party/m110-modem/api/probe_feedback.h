#pragma once

#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdint>
#include <memory>
#include <vector>

namespace m110a {

enum class FeedbackPolicy { Stock, ProbeOnly, ProbeGuided, Guarded4800 };

struct FeedbackStats {
    std::size_t frames = 0;
    std::size_t reduced = 0;
    std::size_t retries = 0;
    std::size_t selected = 0;
};

struct FeedbackControl {
    FeedbackPolicy policy = FeedbackPolicy::Stock;
    // Optional per-receiver instrumentation. Do not share across concurrent decodes.
    std::shared_ptr<FeedbackStats> stats;

    double weight(double error, double power, std::size_t probes) const {
        if (policy == FeedbackPolicy::Stock || policy == FeedbackPolicy::Guarded4800) return 1;
        if (policy == FeedbackPolicy::ProbeOnly) return 0;
        // A boundary frame can contain signalling in place of known probes.
        // No observation means no evidence to override the stock loop.
        if (!probes) return 1;
        if (!(power > 0) || !std::isfinite(power) || !std::isfinite(error)) return 0;
        return std::clamp((0.75 - error / power) / 0.50, 0.0, 1.0);
    }
};

// Guarded4800 uses stock priors everywhere except a separate whole-buffer retry.
// Only use evidence available to the receiver, including the actual EOM word.
template<class Result>
bool marginal_file(const Result& r) {
    const auto margin = r.block_quality_min_db - r.block_quality_threshold_db;
    return r.success && r.eom_sequence && !r.data.empty() && margin >= 0 && margin < 14;
}

template<class Result>
bool prefer_retry(const Result& stock, const Result& retry) {
    return marginal_file(stock) && retry.success && retry.mode == stock.mode &&
           retry.eom_sequence && retry.data.size() == stock.data.size() &&
           retry.quality_db >= stock.quality_db &&
           retry.block_quality_min_db >= stock.block_quality_min_db + 0.1;
}

// Called after producing the new priors. Residuals use the preceding fit and
// its input means, never the just-decoded symbols. Keep the original window.
template<class Tap>
void limit_feedback(const FeedbackControl& control, std::size_t first, std::size_t last,
                    std::size_t period, int taps, int pre,
                    const std::vector<uint8_t>& known,
                    const std::vector<std::complex<double>>& received,
                    const std::vector<std::complex<double>>& previous, Tap tap,
                    std::vector<std::complex<double>>& means, std::vector<double>& variance,
                    double guided_floor = 0.0) {
    if (control.policy == FeedbackPolicy::Stock && !control.stats) return;
    for (std::size_t f = first; f < last; ++f) {
        double error = 0, power = 0;
        std::size_t probes = 0;
        if (control.policy == FeedbackPolicy::ProbeGuided) {
            for (std::size_t n = f*period; n < (f+1)*period; ++n) {
                if (!known[n]) continue;
                std::complex<double> prediction{};
                for (int k = 0; k < taps; ++k) {
                    const auto m = static_cast<long>(n) + pre - k;
                    if (m >= 0 && static_cast<std::size_t>(m) < previous.size())
                        prediction += tap(n, k) * previous[m];
                }
                error += std::norm(received[n] - prediction);
                power += std::norm(received[n]);
                ++probes;
            }
        }
        double w = control.weight(error, power, probes);
        if (control.policy == FeedbackPolicy::ProbeGuided) w = std::max(w, guided_floor);
        if (control.stats) {
            ++control.stats->frames;
            if (w < 1) ++control.stats->reduced;
        }
        if (w == 1) continue;
        for (std::size_t n = f*period; n < (f+1)*period; ++n) {
            if (known[n]) continue;
            means[n] *= w;
            variance[n] = std::max(0.0, 1.0 - std::norm(means[n]));
        }
    }
}

} // namespace m110a

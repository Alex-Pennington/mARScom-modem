// SPDX-License-Identifier: GPL-3.0-or-later
// Included in the offline AppDRx copy. No output feeds back to the receiver.
    struct State60 {
        cplx h;
        double wr = 0, tau = 0;
        std::vector<cplx> g = std::vector<cplx>(2*kWalshRake+1);
        std::vector<double> pw = std::vector<double>(2*kWalshRake+1);
    };
    struct Word60 {
        long long first;
        double quality;
        std::vector<double> soft;
        long earliest;
    };

    Word60 step60(State60& state, int j) const {
        long earliest = long(y_.size());
        const WalshInput in{
            [this, &earliest](double n, double t) {
                const double k = spos(n, t + phase_offset_);
                if (!(k >= 0 && k < double(y_.size()-1))) std::abort();
                earliest = std::min(earliest, long(std::floor(k)));
                return sample(n, t);
            },
            data_start_sym_, h_last_, long((double(y_.size())-spos(0))/(sps_*rate_)),
            sps_, false, [] { return 0; }, rate_};
        const auto* wp = waveform_params(0);
        const auto* ip = interleaver_params(0, 1);
        if (!wp || !ip || ip->input_bits != 40 || ip->bits != 80) std::abort();
        auto& h = state.h;
        auto& wr = state.wr;
        auto& tau = state.tau;
        auto& g = state.g;
        auto& pw = state.pw;
        // Copy the original per-symbol loop and first decoder, never correction or delivery.
#include "cw60_word.inc"
        return {cw06_pack(v), bq, std::move(blk), earliest};
    }

    State60 before60() const {
        State60 s{h_last_};
        step60(s, 0);
        step60(s, 1);
        return s;
    }

    void observe60(const RxResult& stock) const {
        if (!(stock.data_start_sample >= 0 && stock.data_start_sample < double(y_.size())))
            std::abort();
        const long start = long(std::floor(stock.data_start_sample)) + 5120;
        const long edge = start + 5120;
        if (edge + 5120 > long(y_.size())) std::abort();
        const auto a = before60();
        auto control = a;
        const auto native = step60(control, 2);
        std::printf("native60 %lld %.12f %ld\n", native.first, native.quality, edge-native.earliest);
        for (int n : {256, 512}) {
            std::vector<cplx> y(y_.begin()+start, y_.begin()+edge);
            int windows = 0;
            const int hits = cw06_filter(y, 0, n, windows);
            std::printf("filter60 %d %d %d\n", n, hits, windows);
            if (!windows || 2*hits < windows) continue;
            auto filtered = *this;
            std::copy(y.begin(), y.end(), filtered.y_.begin()+start);
            const auto b = filtered.before60();
            auto natural = b;
            const auto full = filtered.step60(natural, 2);
            auto restored = filtered;
            std::copy(y_.begin()+edge-128, y_.begin()+edge, restored.y_.begin()+edge-128);
            if (!std::equal(y_.begin()+edge, y_.end(), filtered.y_.begin()+edge) ||
                !std::equal(y_.begin()+edge-128, y_.end(), restored.y_.begin()+edge-128))
                std::abort();
            double gd = 0, pd = 0, delta = 0;
            for (size_t i = 0; i < a.g.size(); ++i) {
                gd += std::norm(a.g[i]-b.g[i]);
                pd += std::abs(a.pw[i]-b.pw[i]);
            }
            for (long i = edge-128; i < edge; ++i)
                delta += std::norm(y_[i]-filtered.y_[i]);
            std::printf("state60 %lld %.12f %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n",
                        full.first, full.quality, a.tau, b.tau, a.wr, b.wr,
                        std::abs(a.h-b.h), std::sqrt(gd), pd, delta);
            for (int mask = 0; mask < 16; ++mask) {
                // Bit 0 selects the sample tail. Remaining bits select incoming state groups.
                auto s = b;
                if (!(mask & 2)) s.tau = a.tau;
                if (!(mask & 4)) { s.h = a.h; s.wr = a.wr; }
                if (!(mask & 8)) { s.g = a.g; s.pw = a.pw; }
                const auto x = ((mask & 1) ? filtered : restored).step60(s, 2);
                if (x.earliest < edge-128) std::abort();
                auto difference = [&](const Word60& ref) {
                    double d = 0;
                    for (size_t i = 0; i < x.soft.size(); ++i) {
                        if (!std::isfinite(x.soft[i]) || !std::isfinite(ref.soft[i])) std::abort();
                        d = std::max(d, std::abs(x.soft[i]-ref.soft[i]));
                    }
                    return d;
                };
                std::printf("mix60 %d %lld %ld %.12f %.17g %.17g\n", mask, x.first,
                            edge-x.earliest, x.quality, difference(native), difference(full));
            }
        }
    }

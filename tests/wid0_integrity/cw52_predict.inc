// SPDX-License-Identifier: GPL-3.0-or-later
// Inside the offline AppDRx copy. No seeds, expected bits or exposure labels.
    struct Cw52Track {
        double hz = 0, slope = 0, fraction = 0;
        double frequency(int j) const { return hz + slope * (j/9600.); }
        cplx phase(int j) const {
            const double s = j/9600.;
            return std::polar(1., 2*M_PI*s*(hz + .5*slope*s));
        }
    };

    static Cw52Track cw52_fit(const cplx* previous, int arm) {
        constexpr int n = 8192;
        std::vector<cplx> x(n);
        Cw52Track best;
        for (int rate = -128; rate <= 128; rate += 4) {
            std::fill(x.begin(), x.end(), cplx{});
            double sum = 0;
            for (int k = arm; k < 16; k += 2) {
                const int begin = 256 + 288*k;
                for (int j = begin; j < begin+192; ++j) {
                    const double s = j/9600.;
                    x[j] = previous[j] * std::polar(1., -M_PI*rate*s*s);
                    sum += std::norm(previous[j]);
                }
            }
            if (!(sum > 1e-20)) return {};
            cw06_fft(x, false);
            for (int bin = -n/8; bin <= n/8; ++bin) {
                const double f = std::norm(x[(bin+n)%n]) / (8*192*sum);
                if (f > best.fraction) best = {9600.*bin/n, double(rate), f};
            }
        }
        return best;
    }

    // Fit only a complex scale on each target window. Blend the estimates
    // with squared sine weights, which sum to one under half overlap.
    static void cw52_project(std::vector<cplx>& y, const Cw52Track& t, int n,
                             Cw06Trial& arm) {
        const int count = int(y.size()), hop = n/2;
        std::vector<cplx> phase(count), estimate(count);
        std::vector<double> weight(n);
        for (int j = 0; j < count; ++j) phase[j] = t.phase(5120+j);
        for (int j = 0; j < n; ++j) {
            const double w = std::sin(M_PI*(j+.5)/n);
            weight[j] = w*w;
        }
        arm.windows = arm.hits = 0;
        for (int b = -hop; b < count; b += hop) {
            const int lo = std::max(0,b), hi = std::min(b+n,count);
            cplx dot{};
            double sum = 0, power = 0;
            for (int j = lo; j < hi; ++j) {
                const double w = weight[j-b];
                dot += w*std::conj(phase[j])*y[j];
                power += w*std::norm(y[j]);
                sum += w;
            }
            const bool hit = power > 1e-20 && std::norm(dot) >= .1*power*sum;
            if (b+hop < count) {
                ++arm.windows;
                arm.hits += int(hit);
            }
            if (hit)
                for (int j = lo; j < hi; ++j)
                    estimate[j] += weight[j-b]*(dot/sum)*phase[j];
        }
        for (int j = 0; j < count; ++j) y[j] -= estimate[j];
    }

    bool cw52_eligible(const RxResult& x, const Cw06Trial (&views)[2]) const {
        if (x.eom || x.blocks_decoded != 2 || x.bytes.size() != 10 ||
            !cw28_active || !cw28_aligned() || cw06_words.size() < 3 ||
            !cw06_words[2].weak || cw06_words[2].first == cw06_words[2].second ||
            views[0].decoded.bytes != views[1].decoded.bytes ||
            views[0].decoded.end_sym != views[1].decoded.end_sym) return false;
        bool unstable = false;
        for (int i = 0; i < 2; ++i) {
            const auto& v = views[i];
            const auto& a = v.decoded;
            if (v.windows != (40 >> i) || 2*v.hits < v.windows || !a.eom ||
                a.end_by_input || a.eom_bit != 120 || a.blocks_decoded != 4 ||
                a.bytes.size() != 15 || a.wid.raw != 17 || !a.payload_attempted ||
                !std::equal(x.bytes.begin(),x.bytes.end(),a.bytes.begin())) return false;
            long long value = 0;
            for (int j = 10; j < 15; ++j)
                value = (value << 8) | static_cast<unsigned char>(a.bytes[j]);
            int seen = 0;
            for (const auto& w : cw06_words) {
                if (w.arm == i+1 && seen++ == 2) {
                    if (w.first < 0 || w.second != value || w.last != value) return false;
                    unstable |= w.first != value;
                }
            }
            if (seen != 4) return false;
        }
        return unstable;
    }

    bool cw52_predict(const RxResult& stock, Cw06Trial (&pred)[2],
                      Cw52Track (&tracks)[2]) const {
        if (fs_ != 9600 || !(stock.data_start_sample >= 0 &&
                            stock.data_start_sample < double(y_.size()))) return false;
        const auto start = size_t(std::floor(stock.data_start_sample))+10240u;
        if (start+5120 > y_.size()) return false;
        for (int i = 0; i < 2; ++i)
            tracks[i] = cw52_fit(y_.data()+start-5120,i);
        for (int j : {5120,10239}) {
            for (auto& t : tracks)
                if (!(t.fraction >= .25 && std::abs(t.frequency(j)) <= 1200)) return false;
            if (std::abs(tracks[0].frequency(j)-tracks[1].frequency(j)) > 9.375)
                return false;
        }
        for (int i = 0; i < 2; ++i) {
            auto& arm = pred[i];
            std::vector<cplx> y(y_.begin()+start, y_.begin()+start+5120);
            cw52_project(y, tracks[i], 256 << i, arm);
            if (!arm.windows || 2*arm.hits < arm.windows) continue;
            auto view = *this;
            std::copy(y.begin(),y.end(),view.y_.begin()+start);
            auto& r = arm.decoded;
            r.wid = stock.wid;
            r.end_sym = data_start_sym_;
            cw06_arm = i+1;
            const int delay = view.recovery_path_delay();
            decode_walsh({[&view](double n, double tau) { return view.sample(n,tau); },
                          data_start_sym_,h_last_,(long)(((double)y_.size()-spos(0))/(sps_*rate_)),
                          sps_,false,[delay] { return delay; },rate_},r);
        }
        cw06_arm = 0;
        return true;
    }

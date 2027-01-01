// SPDX-License-Identifier: GPL-3.0-or-later
// Offline single-burst test. Input is the original receiver state only.
// One slot per shared time, at multiples of 256 audio samples from data start.
    inline static thread_local std::vector<int> cw23_narrow, cw23_wide;
    mutable unsigned cw23_frames = 0;

    int cw23_word(const RxResult& x) const {
        if (!x.eom || x.eom_bit != 8*long(x.bytes.size()) || x.bytes.size() < 15 ||
            !x.payload_attempted || !x.wid.checksum_ok || x.wid.raw != 17 ||
            x.wid.waveform != 0 || x.wid.interleaver != 1 || x.wid.constraint != 7 ||
            !(cw23_frames & (cw23_frames-1))) return -1;
        for (size_t j = 2; j < x.bytes.size()/5 && j < cw06_words.size(); ++j) {
            const auto& w = cw06_words[j];
            if (w.arm || !w.alt || w.weak || !(w.quality >= .25 && w.quality < .32) ||
                w.first < 0 || w.second < 0 || w.first == w.second)
                continue;
            long long value = 0;
            for (size_t k = 5*j; k < 5*j+5; ++k)
                value = (value << 8) | static_cast<unsigned char>(x.bytes[k]);
            if (value != w.last) continue;
            int run = 0, previous = 0;
            for (size_t i = 20*j; i < 20*(j+1) &&
                 i < cw23_narrow.size() && i < cw23_wide.size(); ++i) {
                const int a = cw23_narrow[i], b = cw23_wide[i];
                if (a == 999 || b == 999 || std::abs(2*a-b) > 2) {
                    run = 0;
                    continue;
                }
                run = run && std::abs(b-previous) <= 1 ? run+1 : 1;
                previous = b;
                if (run >= 8) return int(j);
            }
        }
        return -1;
    }

// Counterfactual only. No return value or delivery path.
    void cw23_views(const RxResult& stock, int word, Cw06Trial (&test)[2]) const {
        if (word < 2 || fs_ != 9600 ||
            !(stock.data_start_sample >= 0 && stock.data_start_sample < double(y_.size()))) return;
        const auto start = size_t(std::floor(stock.data_start_sample))+5120u*word;
        if (start+5120 > y_.size()) return;
        for (int i = 0; i < 2; ++i) {
            auto& arm = test[i];
            std::vector<cplx> y(y_.begin()+start, y_.begin()+start+5120);
            arm.hits = cw06_filter(y, 0, 256 << i, arm.windows);
            if (!arm.windows || 2*arm.hits < arm.windows) continue;
            auto view = *this;
            std::copy(y.begin(), y.end(), view.y_.begin()+start);
            auto& r = arm.decoded;
            r.wid = stock.wid;
            r.end_sym = data_start_sym_;
            cw06_arm = i+1;
            const int delay = view.recovery_path_delay();
            decode_walsh({[&view](double n, double tau) { return view.sample(n, tau); },
                          data_start_sym_, h_last_, (long)(((double)y_.size()-spos(0))/(sps_*rate_)),
                          sps_, false, [delay] { return delay; }, rate_}, r);
        }
        cw06_arm = 0;
    }

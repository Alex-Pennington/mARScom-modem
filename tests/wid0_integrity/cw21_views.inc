// SPDX-License-Identifier: GPL-3.0-or-later
// Counterfactual only. No return value or delivery path.
    void cw21_views(const RxResult& stock, Cw06Trial (&test)[2]) const {
        if (fs_ != 9600 || stock.eom || !stock.payload_attempted ||
            stock.bytes.size() < 10 || stock.bytes.size() != 5u*stock.blocks_decoded ||
            !(stock.data_start_sample >= 0 && stock.data_start_sample < double(y_.size())) ||
            cw06_words.size() != size_t(stock.blocks_decoded)+1) return;
        const auto& w = cw06_words.back();
        if (w.arm || !w.weak || w.first < 0 || w.second < 0 || w.first == w.second) return;
        auto header = *this;
        header.cw02_frames = 0;
        if (!header.cw02_confirm(stock)) return;
        const auto start = size_t(std::floor(stock.data_start_sample))+5120u*stock.blocks_decoded;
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

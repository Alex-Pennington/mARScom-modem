// SPDX-License-Identifier: GPL-3.0-or-later
// Inserted into a temporary AppDRx only. Never admit a different waveform.
    bool cw02_filter = false;
    unsigned cw02_frames = 0;

    bool cw02_confirm(const RxResult& r) {
        if (!r.wid.checksum_ok || r.wid.waveform != 0 || r.wid.interleaver != 1 ||
            r.wid.constraint != 7 || nfixed_ != 9) return false;
        for (int remaining = 0; remaining < 3; ++remaining) {
            const long sf = data_start_sym_ - (1L + remaining) * sf_len_;
            const double t = spos(sf);
            if (t < 0 || spos(sf + sf_len_) >= double(y_.size()) ||
                corr_at(t, fixed_chips_) < gate(nfixed_)) continue;
            const auto gain = fixed_gain(sf);
            auto field = [&](int first, int n, const int* pn) {
                int v = 0;
                for (int s = 0; s < n; ++s) {
                    double scores[4];
                    walsh_scores(sf + (first + s) * kWalshLen, s, pn, gain, scores);
                    const auto best = std::max_element(scores, scores + 4);
                    if (std::count(scores, scores + 4, *best) != 1) return -1;
                    v = (v << 2) | int(best - scores);
                }
                return v;
            };
            const int count = field(nfixed_, kCountSyms, kCountPN);
            int decoded = -1;
            if (count >= 0 && count_from_bits(count, decoded) && decoded == remaining &&
                field(nfixed_ + kCountSyms, kWidSyms, kWidPN) == r.wid.raw)
                cw02_frames |= 1u << remaining;
        }
        return (cw02_frames & (cw02_frames - 1)) != 0;
    }

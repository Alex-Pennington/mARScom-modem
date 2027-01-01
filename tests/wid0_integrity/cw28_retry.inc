// SPDX-License-Identifier: GPL-3.0-or-later
// Single-burst fixture only. Scan state lives only until the next observe18.
    inline static thread_local std::vector<int> cw28_bins[2];
    mutable bool cw28_active = false;

    static bool cw28_aligned() {
        int run = 0, previous = 0;
        for (size_t i = 0; i < std::min(cw28_bins[0].size(), cw28_bins[1].size()); ++i) {
            const int a = cw28_bins[0][i], b = cw28_bins[1][i];
            if (a == 999 || b == 999 || std::abs(b-2*a) > 2) {
                run = 0;
                continue;
            }
            run = run && std::abs(b-previous) <= 1 ? run+1 : 1;
            if (run >= 8) return true;
            previous = b;
        }
        return false;
    }

    RxResult cw28_trial(const RxResult& stock, const Cw06Trial (&arms)[2]) const {
        if (stock.eom || !stock.acquired || !stock.payload_attempted ||
            !stock.wid.checksum_ok || stock.wid.raw != 17 || stock.wid.waveform != 0 ||
            stock.wid.interleaver != 1 || stock.wid.constraint != 7 ||
            !cw28_active || !cw28_aligned() || stock.blocks_decoded < 2 ||
            stock.bytes.size() != 5u*stock.blocks_decoded) return stock;
        const size_t j = stock.blocks_decoded;
        if (cw06_words.size() <= j) return stock;
        const auto& rejected = cw06_words[j];
        if (rejected.arm || !rejected.weak || rejected.first < 0 ||
            rejected.second < 0 || rejected.first == rejected.second) return stock;
        const auto& a = arms[0].decoded;
        const auto& b = arms[1].decoded;
        if (a.bytes.size() != stock.bytes.size()+5 || a.bytes != b.bytes ||
            !std::equal(stock.bytes.begin(), stock.bytes.end(), a.bytes.begin()) ||
            a.end_sym != b.end_sym || a.end_sym <= stock.end_sym ||
            a.blocks_decoded != b.blocks_decoded) return stock;
        long long value = 0;
        for (size_t k = stock.bytes.size(); k < a.bytes.size(); ++k)
            value = (value << 8) | a.bytes[k];
        for (int i = 0; i < 2; ++i) {
            const auto& v = arms[i];
            const auto& x = v.decoded;
            if (v.windows != (40 >> i) || 2*v.hits < v.windows ||
                !x.payload_attempted || x.wid.raw != stock.wid.raw || !x.eom ||
                x.eom_bit != 8*long(x.bytes.size())) return stock;
            size_t seen = 0;
            for (const auto& w : cw06_words) {
                if (w.arm != i+1) continue;
                if (seen++ == j && (w.first != value || w.second != value || w.last != value))
                    return stock;
            }
            if (seen <= j) return stock;
        }
        // Keep acquisition and header metadata. Only adopt a complete native decode.
        auto trial = stock;
        trial.bytes = a.bytes;
        trial.eom = a.eom;
        trial.eom_bit = a.eom_bit;
        trial.blocks_decoded = a.blocks_decoded;
        trial.end_sym = a.end_sym;
        trial.end_sample = spos(double(a.end_sym));
        trial.end_by_input = a.end_by_input;
        trial.walsh_alt_blocks = a.walsh_alt_blocks;
        trial.reencode_agree = a.reencode_agree;
        trial.probe_quality = a.probe_quality;
        return trial;
    }

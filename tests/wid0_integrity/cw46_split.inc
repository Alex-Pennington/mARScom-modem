// SPDX-License-Identifier: GPL-3.0-or-later
// Offline fallback only after the unchanged CW40 retry abstained.
// D.5.4.3 puts the 32-bit marker immediately after data, then zero fill.
    RxResult cw46_split(const RxResult& stock, const Cw06Trial (&arms)[2]) const {
        if (stock.eom || !stock.acquired || !stock.payload_attempted ||
            !stock.wid.checksum_ok || stock.wid.raw != 17 || stock.wid.waveform != 0 ||
            stock.wid.interleaver != 1 || stock.wid.constraint != 7 ||
            !cw28_active || !cw28_aligned() || stock.blocks_decoded != 2 ||
            stock.bytes.size() != 5u*stock.blocks_decoded) return stock;
        const size_t j = stock.blocks_decoded;
        if (cw06_words.size() <= j) return stock;
        const auto& rejected = cw06_words[j];
        if (rejected.arm || !rejected.weak || rejected.first < 0 ||
            rejected.second < 0 || rejected.first == rejected.second) return stock;
        const auto& a = arms[0].decoded;
        const auto& b = arms[1].decoded;
        if (a.bytes.size() != stock.bytes.size()+4 || a.bytes != b.bytes ||
            !std::equal(stock.bytes.begin(), stock.bytes.end(), a.bytes.begin()) ||
            a.end_sym != b.end_sym || a.end_sym <= stock.end_sym ||
            a.blocks_decoded != b.blocks_decoded) return stock;
        if (a.blocks_decoded != stock.blocks_decoded+2 || stock.end_sym < 0 ||
            stock.eom_bit != -1 || stock.end_by_input || a.end_by_input || b.end_by_input ||
            !(spos(double(a.end_sym)) <= double(y_.size()))) return stock;

        auto frame = a.bytes;
        for (int shift = 24; shift >= 0; shift -= 8)
            frame.push_back(uint8_t(kEOM >> shift));
        frame.resize(20, 0);
        uint32_t bits = 0;
        long pos = 0;
        for (auto byte : frame) {
            for (int bit = 7; bit >= 0; --bit) {
                bits = (bits << 1) | ((byte >> bit) & 1);
                if (++pos >= 32 && bits == kEOM && pos-32 != a.eom_bit) return stock;
            }
        }
        if (cw06_words.size() != j+1+2*(j+2)) return stock;
        for (int i = 0; i < 2; ++i) {
            const auto& v = arms[i];
            const auto& x = v.decoded;
            if (v.windows != (40 >> i) || 2*v.hits < v.windows || v.hits > v.windows ||
                !x.payload_attempted || x.wid.raw != stock.wid.raw || !x.eom ||
                x.eom_bit != 8*long(x.bytes.size())) return stock;
            for (size_t k = 0; k < j+2; ++k) {
                const auto& w = cw06_words[j+1+i*(j+2)+k];
                long long value = 0;
                for (size_t p = k*5; p < k*5+5; ++p)
                    value = (value << 8) | frame[p];
                if (w.arm != i+1 || w.first != value || w.second != value || w.last != value)
                    return stock;
            }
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

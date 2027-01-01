// SPDX-License-Identifier: GPL-3.0-or-later
// Offline single-burst test. Input is the original receiver state only.
// One slot per shared time, at multiples of 256 audio samples from data start.
    inline static thread_local std::vector<int> cw20_narrow, cw20_wide;
    mutable unsigned cw20_frames = 0;

    bool cw20_withhold(const RxResult& x) const {
        if (!x.eom || x.eom_bit != 8*long(x.bytes.size()) || x.bytes.size() < 15 ||
            !x.payload_attempted || !x.wid.checksum_ok || x.wid.raw != 17 ||
            x.wid.waveform != 0 || x.wid.interleaver != 1 || x.wid.constraint != 7 ||
            !(cw20_frames & (cw20_frames-1))) return false;
        for (size_t j = 2; j < x.bytes.size()/5 && j < cw06_words.size(); ++j) {
            const auto& w = cw06_words[j];
            if (w.arm || w.alt || w.weak || !(w.quality >= .25 && w.quality < .32) ||
                w.first < 0 || w.second < 0 || w.first == w.second || w.last != w.second)
                continue;
            long long value = 0;
            for (size_t k = 5*j; k < 5*j+5; ++k)
                value = (value << 8) | static_cast<unsigned char>(x.bytes[k]);
            if (value != w.last) continue;
            int run = 0, previous = 0;
            for (size_t i = 20*j; i < 20*(j+1) &&
                 i < cw20_narrow.size() && i < cw20_wide.size(); ++i) {
                const int a = cw20_narrow[i], b = cw20_wide[i];
                if (a == 999 || b == 999 || std::abs(2*a-b) > 2) {
                    run = 0;
                    continue;
                }
                run = run && std::abs(b-previous) <= 1 ? run+1 : 1;
                previous = b;
                if (run >= 8) return true;
            }
        }
        return false;
    }

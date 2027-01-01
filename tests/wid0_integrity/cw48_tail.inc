// SPDX-License-Identifier: GPL-3.0-or-later
// Diagnostic only. Identify a damaged third word next to a stable marker tail.
// Never make a delivery decision here or change the native or CW46 result.
static bool cw48_probe(const AppDRx& rx, const RxResult& x,
                       const std::vector<Cw06Word>& words) {
    if (!x.acquired || !x.payload_attempted || !x.wid.checksum_ok || x.wid.raw != 17 ||
        x.wid.waveform != 0 || x.wid.interleaver != 1 || x.wid.constraint != 7 ||
        x.eom || x.eom_bit != -1 || !x.end_by_input || x.blocks_decoded != 4 ||
        x.bytes.size() != 20 || words.size() != 4 || !rx.cw28_active ||
        !rx.cw28_aligned()) return false;
    for (int j = 0; j < 4; ++j) {
        const auto& w = words[j];
        long long value = 0;
        for (int i = 5*j; i < 5*j+5; ++i) value = (value << 8) | x.bytes[i];
        if (w.arm || w.last != value || w.first < 0 || w.second < 0) return false;
        if (j == 2) {
            if (!w.alt || w.weak || !(w.quality >= .25) || w.first == w.second ||
                (w.last & 255) == 0x4b) return false;
        } else if (w.first != value || w.second != value) return false;
    }
    return words[3].last == 0x65a5b20000LL;
}

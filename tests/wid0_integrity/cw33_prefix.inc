// SPDX-License-Identifier: GPL-3.0-or-later
// Offline only. No labels or transmitter bytes. Only read prior accepted words.
static bool cw33_prefix(const RxResult& x, const std::vector<Cw06Word>& words) {
    if (x.eom || !x.acquired || !x.payload_attempted || !x.wid.checksum_ok ||
        x.wid.raw != 17 || x.wid.waveform != 0 || x.wid.constraint != 7 ||
        x.wid.interleaver != 1 || x.blocks_decoded < 2 ||
        x.bytes.size() != 5u*size_t(x.blocks_decoded) ||
        words.size() != size_t(x.blocks_decoded)+1) return false;
    for (size_t i = 0; i < size_t(x.blocks_decoded); ++i) {
        const auto& w = words[i];
        long long value = 0;
        for (size_t j = 5*i; j < 5*i+5; ++j)
            value = (value << 8) | static_cast<unsigned char>(x.bytes[j]);
        if (w.arm || w.first != value || w.second != value || w.last != value)
            return false;
    }
    return true;
}

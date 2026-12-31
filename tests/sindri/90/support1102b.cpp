// SPDX-License-Identifier: GPL-3.0-or-later
// Output only positions where a supplied payload change moves a symbol.
#include "modem/m110a_codec.h"
#include <algorithm>
#include <iostream>
#include <stdexcept>

void probe(m110a::ModeId mode, const char* label, int size, bool sweep) {
    std::vector<int> data(8 * size);
    for (int i = 0; i < size; ++i)
        for (int k = 0; k < 8; ++k)
            data[8*i+k] = ((73*i+29) >> k) & 1;
    auto encode = [mode](const auto& bits, bool eom) {
        m110a::M110ACodec codec(mode);
        return codec.encode_bits_with_probes(bits, eom);
    };
    auto ref = encode(data, true);
    const size_t end = size * 8 * 4; // 600 bps at 2400 symbols/s
    auto prefix = [&](const auto& bits, const auto& symbols) {
        if (!sweep && size != 3960) return;
        auto plain = encode(bits, false);
        if (plain.size() < end || symbols.size() < end ||
            !std::equal(plain.begin(), plain.begin()+end, symbols.begin()))
            throw std::runtime_error("end marker affected data");
    };
    prefix(data, ref);
    auto test = [&](int byte, int mask) {
        auto bits = data;
        for (int k = 0; k < 8; ++k)
            bits[8*byte+k] ^= (mask >> k) & 1;
        auto changed = encode(bits, true);
        prefix(bits, changed);
        if (changed.size() != ref.size()) throw std::runtime_error("unexpected size");
        std::cout << label << ' ' << size << ' ' << byte << ' ' << mask << ' ' << ref.size();
        for (size_t i = 0; i < ref.size(); ++i)
            if (changed[i] != ref[i]) std::cout << ' ' << i;
        std::cout << '\n';
    };
    test(size-1, 0);
    if (sweep) {
        for (int byte : {size-1, size-2, size-size/4})
            for (int m = 1; m <= 255; ++m) test(byte, m);
    } else {
        // First whole byte starting in a completely omitted physical block.
        // Flip the same bit a full block earlier as a near-boundary control.
        const int first = size == 2178 ? 2172 : size == 4356 ? 4343 : 3870;
        const int back = size == 2178 ? 12 : size == 4356 ? 23 : 45;
        test(first, 1);
        test(first-back, 1);
        for (int byte : {size-1, size/2})
            for (int k = 0; k < 8; ++k) test(byte, 1 << k);
    }
}

int main() {
    using M = m110a::ModeId;
    probe(M::M600L, "600L", 720, true);
    probe(M::M600S, "600S", 90, true);
    probe(M::M150S, "150S", 2178, false);
    probe(M::M300S, "300S", 4356, false);
    probe(M::M600S, "600S", 3960, false);
}

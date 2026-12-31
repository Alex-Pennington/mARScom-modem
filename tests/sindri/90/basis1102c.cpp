// SPDX-License-Identifier: GPL-3.0-or-later
// Emit changed data-symbol positions only. Use the real block encoder on fresh bytes.
#include "modem/m110a_codec.h"
#include <algorithm>
#include <iostream>
#include <stdexcept>

using M = m110a::ModeId;

void measure(M mode, const char* label, int size, int begin, int count, bool edge) {
    std::vector<int> data(8 * size);
    for (int i = 0; i < size; ++i)
        for (int k = 0; k < 8; ++k)
            data.at(8*i+k) = ((53*i+7) >> k) & 1;
    auto encode = [mode](const auto& bits, bool eom) {
        m110a::M110ACodec codec(mode);
        return codec.encode_bits_with_probes(bits, eom);
    };
    auto ref = encode(data, true);
    auto test = [&](int start, unsigned mask) {
        auto bits = data;
        for (unsigned m = mask, j = 0; m; ++j, m >>= 1)
            bits.at(start+j) ^= m & 1u;
        auto alt = encode(bits, true);
        if (ref.size() != alt.size()) throw std::runtime_error("length");
        if (edge || size == 3960) {
            // Match the plain 600 bps stream through the last payload symbol.
            auto plain = encode(bits, false);
            const size_t end = size * 8 * 4;
            if (plain.size() < end || alt.size() < end ||
                !std::equal(plain.begin(), plain.begin()+end, alt.begin()))
                throw std::runtime_error("prefix");
        }
        std::cout << label << ' ' << size << ' ' << start << ' ' << mask << ' ' << ref.size();
        for (size_t j = 0; j < ref.size(); ++j)
            if (alt[j] != ref[j]) std::cout << ' ' << j;
        std::cout << '\n';
    };
    test(begin, 0);
    for (int j = 0; j < count; ++j) test(begin+j, 1);
    if (edge) {
        for (unsigned mask : {0x0101u, 0x8001u, 0x55aau, 0xffffu, 0x81f0u, 0xc540u, 0x3980u, 0x8a80u, 0x0115u, 0x0714u})
            test(begin, mask);
    } else {
        test(begin+count, 1);
        test(8*size-1, 1);
    }
}

int main() {
    measure(M::M150S, "150S", 2178, 192*90, 90, false);
    measure(M::M300S, "300S", 4356, 192*180, 180, false);
    measure(M::M600S, "600S", 3960, 85*360, 360, false);
    measure(M::M600L, "600L", 1080, 1080*8-16, 16, true);
    measure(M::M600S, "600S", 135, 135*8-16, 16, true);
}

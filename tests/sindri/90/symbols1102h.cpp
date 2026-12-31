// SPDX-License-Identifier: GPL-3.0-or-later
// Emit one clean 600S data section including every physical probe.
#include "modem/m110a_codec.h"
#include <iostream>
#include <vector>

int main() {
    int size;
    if (!(std::cin >> size) || size < 45 || size > 5000) return 2;
    std::vector<int> bits;
    bits.reserve(8 * size);
    for (int i = 0; i < size; ++i) {
        int value;
        if (!(std::cin >> value) || value < 0 || value > 255) return 2;
        for (int k = 0; k < 8; ++k) bits.push_back((value >> k) & 1);
    }
    auto symbols = m110a::M110ACodec(m110a::ModeId::M600S).encode_bits_with_probes(bits, false);
    for (const auto& v : symbols) {
        const float iq[] = {v.real(), v.imag()};
        std::cout.write(reinterpret_cast<const char*>(iq), sizeof(iq));
    }
    return std::cout ? 0 : 1;
}

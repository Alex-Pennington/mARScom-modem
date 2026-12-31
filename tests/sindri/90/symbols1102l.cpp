// SPDX-License-Identifier: GPL-3.0-or-later
// Emit 600S or 600L with selectable EOM for fixed-timing checker controls.
#include "modem/m110a_codec.h"
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::string mode;
    int size, end;
    if (!(std::cin >> mode >> size >> end) || size < 1 || size > 5000 || (end != 0 && end != 1) ||
        (mode != "600S" && mode != "600L")) return 2;
    std::vector<int> bits;
    for (int i = 0; i < size; ++i) {
        int value;
        if (!(std::cin >> value) || value < 0 || value > 255) return 2;
        for (int k = 0; k < 8; ++k) bits.push_back((value >> k) & 1);
    }
    auto id = mode == "600S" ? m110a::ModeId::M600S : m110a::ModeId::M600L;
    for (auto v : m110a::M110ACodec(id).encode_bits_with_probes(bits, end != 0)) {
        const float iq[] = {v.real(), v.imag()};
        std::cout.write(reinterpret_cast<const char*>(iq), sizeof(iq));
    }
    return std::cout ? 0 : 1;
}

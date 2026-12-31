// SPDX-License-Identifier: GPL-3.0-or-later
// Produce a complete marked short-mode data section, including EOM, flush and probes.
#include "modem/m110a_codec.h"
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::string mode;
    int size;
    if (!(std::cin >> mode >> size) || size < 1 || size > 5000 ||
        (mode != "150S" && mode != "300S")) return 2;
    std::vector<int> bits;
    for (int i = 0; i < size; ++i) {
        int value;
        if (!(std::cin >> value) || value < 0 || value > 255) return 2;
        for (int k = 0; k < 8; ++k) bits.push_back((value >> k) & 1);
    }
    auto id = mode == "150S" ? m110a::ModeId::M150S : m110a::ModeId::M300S;
    for (auto v : m110a::M110ACodec(id).encode_bits_with_probes(bits, true)) {
        const float iq[] = {v.real(), v.imag()};
        std::cout.write(reinterpret_cast<const char*>(iq), sizeof(iq));
    }
    return std::cout ? 0 : 1;
}

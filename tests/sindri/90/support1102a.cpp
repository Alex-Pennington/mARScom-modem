// SPDX-License-Identifier: GPL-3.0-or-later
// Emit only changed symbol coordinates. No channel, receiver or audio.
#include <cstdint>
#include <iostream>
#include "modem/m110a_codec.h"

int main(int argc, char** argv) {
    constexpr int block = 2880;
    std::vector<int> data(4 * block);
    for(int j = 0; j < 4 * block; ++j)
        data[j] = ((37 * (j / 8) + 11) >> (j % 8)) & 1;
    auto encode = [](const auto& bits) {
        m110a::M110ACodec codec(m110a::ModeId::M600L);
        return codec.encode_bits_with_probes(bits, true);
    };
    const auto ref = encode(data);
    if(ref.size() != 5 * 288 * 40) return 1;
    if(argc != 2 || argv[1][0] < '1' || argv[1][0] > '4' || argv[1][1]) return 3;
    const int end = (argv[1][0]-'0') * block;
    for(int j : {0, end - 1440, end-7, end-6, end-5, end-4, end-3, end-2, end-1}) {
        auto claim = data;
        if(j) claim[j] ^= 1;
        const auto changed = encode(claim);
        if(ref.size() != changed.size()) return 2;
        std::cout << j;
        for(size_t i = 0; i < ref.size(); ++i)
            if(ref[i] != changed[i]) std::cout << ' ' << i;
        std::cout << '\n';
    }
}

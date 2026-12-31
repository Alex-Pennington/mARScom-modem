// SPDX-License-Identifier: GPL-3.0-or-later
// Emit the encoder permutation or the support of controlled payload changes.
#include "modem/m110a_codec.h"
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using M = m110a::ModeId;
const std::map<std::string, M> modes{
    {"150S", M::M150S}, {"300S", M::M300S},
    {"600S", M::M600S}, {"600L", M::M600L}};

void permutation(M mode) {
    m110a::MultiModeInterleaver inter(mode);
    int n = inter.block_size();
    // A soft bit cannot hold the full index. Interleave one binary digit at a time.
    std::vector<int> src(n);
    for (int place = 1; place < n; place *= 2) {
        std::vector<int8_t> bits(n);
        for (int i = 0; i < n; ++i) bits[i] = (i & place) != 0;
        auto lane = inter.interleave(bits);
        for (int j = 0; j < n; ++j) src[j] += place*lane.at(j);
    }
    for (int i : src) std::cout << ' ' << i;
    std::cout << '\n';
}

void check(const std::string& label, int size, int bias, bool end, std::istringstream& row) {
    auto mode = modes.at(label);
    std::vector<int> bits(8*size);
    for (int i = 0; i < size; ++i)
        for (int k = 0; k < 8; ++k)
            bits.at(8*i+k) = ((101*i+bias) >> k) & 1;
    auto ref = m110a::M110ACodec(mode).encode_bits_with_probes(bits, end);
    int bit;
    while (row >> bit) bits.at(bit) ^= 1;
    auto alt = m110a::M110ACodec(mode).encode_bits_with_probes(bits, end);
    if (ref.size() != alt.size()) throw std::runtime_error("different length");
    std::cout << ref.size();
    for (size_t i = 0; i < ref.size(); ++i)
        if (alt[i] != ref[i]) std::cout << ' ' << i;
    std::cout << '\n';
}

int main(int argc, char** argv) {
    if (argc == 2) {
        permutation(modes.at(argv[1]));
        return 0;
    }
    std::string raw;
    while (std::getline(std::cin, raw)) {
        std::istringstream row(raw);
        std::string label;
        int size, bias, end;
        if (!(row >> label >> size >> bias >> end) || size < 1 || size > 5000)
            throw std::runtime_error("bad fixture");
        check(label, size, bias, end != 0, row);
    }
}

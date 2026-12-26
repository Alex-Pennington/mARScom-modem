#include "modem/viterbi.h"

#include <iostream>
#include <random>

using m110a::ViterbiDecoder;

void flush(ViterbiDecoder& decoder) {
    for (uint8_t bit : decoder.flush_decoder()) std::cout << static_cast<int>(bit);
    std::cout << '\n';
}

int main() {
    std::mt19937 rng(600);
    for (int depth : {1, 2, 7, 35, 128}) {
        ViterbiDecoder::Config config;
        config.traceback_length = depth;
        ViterbiDecoder decoder(config);
        for (unsigned i = 0; i < 24000; ++i) {
            const int a = static_cast<int>(rng() % 255) - 127;
            const int b = static_cast<int>(rng() % 255) - 127;
            const bool erasure = i % 113 < 39;
            std::cout << decoder.decode_soft(erasure ? 0 : a, erasure ? 0 : b) + 1;
            if (i % 231 == 100) {
                auto copy = decoder;
                flush(copy);
                for (int j = 0; j < 180; ++j)
                    std::cout << copy.decode_soft(54, -67) + 1;
                flush(copy);
            }
            if (i % 318 == 57) {
                flush(decoder);
                flush(decoder);
            }
            if (i % 531 == 17) decoder.reset();
        }
        flush(decoder);
    }
}

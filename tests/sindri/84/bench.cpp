#include "modem/viterbi.h"

#include <chrono>
#include <cstdlib>
#include <iostream>
#include <random>

int main(int argc, char** argv) {
    if (argc != 4) return 2;
    const int lag = std::atoi(argv[1]);
    const size_t steps = std::strtoul(argv[2], nullptr, 10);
    const int repeats = std::atoi(argv[3]);
    if (lag <= 0 || !steps || repeats <= 0) return 2;
    std::mt19937 rng(600);
    std::vector<m110a::soft_bit_t> soft(2 * steps);
    for (auto& value : soft) value = static_cast<int>(rng() % 255) - 127;
    size_t checksum = 0;
    const auto start = std::chrono::steady_clock::now();
    for (int i = 0; i < repeats; ++i) {
        std::vector<uint8_t> output;
        {
            m110a::ViterbiDecoder::Config config;
            config.traceback_length = lag;
            m110a::ViterbiDecoder decoder(config);
            decoder.decode_block(soft, output);
        }
        checksum += output[(137 * i) % steps];
    }
    const auto elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - start);
    std::cout << lag << ' ' << steps << ' ' << elapsed.count() / repeats << ' ' << checksum << '\n';
}

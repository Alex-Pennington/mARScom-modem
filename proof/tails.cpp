// Temporary probe: excised frames when a 60 s burst from chain.py is followed by 2 s of zeros or of
// white noise at a level below the burst's RMS. Args: levels(comma list, 0 = zeros) trim wav payload [wav payload]...
#include "api/modem.h"
#include "m110a/m75_rx.h"
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <string>
#include <vector>
using namespace m110a;
using namespace m110a::api;

static std::string slurp(const char* p) {
    std::ifstream f(p, std::ios::binary);
    return std::string(std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>());
}

int main(int argc, char** argv) {
    std::vector<int> levels;
    for (const char* q = argv[1]; *q; q++)
        if (q == argv[1] || q[-1] == ',') levels.push_back(atoi(q));
    const size_t trim = atoi(argv[2]);  // samples cut from the capture's end
    for (int a = 3; a + 1 < argc; a += 2) {
        const std::string w = slurp(argv[a]), text = slurp(argv[a + 1]);
        Samples burst;
        for (size_t i = 44; i + 1 < w.size(); i += 2)
            burst.push_back(static_cast<int16_t>(static_cast<uint8_t>(w[i]) | (static_cast<uint8_t>(w[i + 1]) << 8)) / 32768.0f);
        burst.resize(burst.size() - trim);
        double p = 0;
        for (float v : burst) p += static_cast<double>(v) * v;
        const double rms = std::sqrt(p / burst.size());
        for (int below : levels) {
            Samples s = burst;
            std::mt19937 rng(1000u * static_cast<unsigned>(a) + below);
            std::normal_distribution<double> n(0.0, rms * std::pow(10.0, -below / 20.0));
            for (int i = 0; i < 96000; i++) {
                double v = below ? n(rng) : 0.0;
                s.push_back(static_cast<float>(std::max(-32768.0, std::min(32767.0, std::round(v * 32768.0))) / 32768.0));
            }
            RxConfig cfg; cfg.sample_rate = 48000; cfg.mode = Mode::AUTO;
            std::ofstream sink;
            std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
            std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
            m75::last_rx() = m75::RxOut();
            const DecodeResult r = decode(s, cfg);
            const long hits = m75::last_rx().excised_frames;
            std::cout.rdbuf(o); std::cerr.rdbuf(e);
            printf("%s tail %d excised %ld exact %d eom %d\n", argv[a], below, hits,
                   std::string(r.data.begin(), r.data.end()) == text, r.eom_detected);
            fflush(stdout);
        }
    }
}

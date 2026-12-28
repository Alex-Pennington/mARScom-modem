// Temporary probe: the base floor pool at each hit frame of a chain.py burst followed by zeros or
// by white noise. Built against the base library. Args: wav [wav]...
#include "api/modem.h"
#include "m110a/m75_excise.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <random>
#include <string>
#include <vector>
using namespace m110a;

int main(int argc, char** argv) {
    for (int a = 1; a < argc; a++) {
        std::ifstream f(argv[a], std::ios::binary);
        const std::string w{std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>()};
        std::vector<float> burst;
        for (size_t i = 44; i + 1 < w.size(); i += 2)
            burst.push_back(static_cast<int16_t>(static_cast<uint8_t>(w[i]) | (static_cast<uint8_t>(w[i + 1]) << 8)) / 32768.0f);
        double e = 0;
        for (float v : burst) e += static_cast<double>(v) * v;
        const double rms = std::sqrt(e / burst.size());
        for (int below : {0, 10, 40}) {
            std::vector<float> s = burst, out;
            std::mt19937 rng(7);
            std::normal_distribution<double> noise(0.0, rms * std::pow(10.0, -below / 20.0));
            for (int i = 0; i < 96000; i++) s.push_back(below ? static_cast<float>(noise(rng)) : 0.0f);
            m75::ExciseState st;
            m75::excise(s, 48000, 1800, out, nullptr, m75::ExciseTuning(), &st, true);
            const long nf = st.spectra, nb = static_cast<long>(st.pw.size()) / nf;
            const long fb0 = 68 - 12, fb1 = 239 - 12;
            for (long fr = 0; fr < static_cast<long>(st.fl.size()); fr++) {
                if (!st.hit[fr]) continue;
                double peak = 0;
                for (long k = 0; k < nb; k++) peak = std::max<double>(peak, st.pw[fr * nb + k]);
                std::vector<float> all, nz, own;
                for (long g = std::max(0L, fr - 32); g <= std::min(nf - 1, fr + 32); g++)
                    for (long k = fb0; k <= fb1; k++) {
                        all.push_back(st.pw[g * nb + k]);
                        if (st.pw[g * nb + k] != 0.0f) nz.push_back(st.pw[g * nb + k]);
                        if (g <= fr) own.push_back(st.pw[g * nb + k]);  // this frame and the 32 before it
                    }
                auto db = [&](std::vector<float>& v) {
                    std::nth_element(v.begin(), v.begin() + v.size() / 2, v.end());
                    return 10 * std::log10(peak / (v[v.size() / 2] / std::log(2.0)));
                };
                const double share = 1.0 - double(nz.size()) / all.size();
                const double da = db(all), dz = db(nz), dp = db(own);
                printf("%s tail %d: frame %ld of %ld, zero share %.3f, peak over floor: all %.2f dB, without zeros %.2f dB, "
                       "preceding frames only %.2f dB\n", argv[a], below, fr, nf, share, da, dz, dp);
            }
        }
    }
}

// Temporary probe: which short 75 bps bursts next to digital zeros get an interference hit,
// and what the floor pool looks like at the hit frame.
#include "api/modem.h"
#include "m110a/m75_rx.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace m110a;
using namespace m110a::api;

static Samples make(Mode m, const std::string& text, int lead, int tail) {
    TxConfig t; t.mode = m; t.sample_rate = 48000; t.include_leading_symbols = false;
    ModemTX tx(t);
    auto e = tx.encode(std::vector<uint8_t>(text.begin(), text.end()));
    Samples s(lead, 0.0f);
    s.insert(s.end(), e.value().begin(), e.value().end());
    s.insert(s.end(), tail, 0.0f);
    return s;
}

static void floors(const Samples& s) {
    m75::ExciseState st; m75::ExciseStats ex; std::vector<float> out;
    m75::excise(s, 48000, 1800, out, &ex, m75::ExciseTuning(), &st, true);
    const long nf = st.spectra, nb = static_cast<long>(st.pw.size()) / nf;
    const long klo = 12, fb0 = 68 - klo, fb1 = 239 - klo;
    for (long f = 0; f < static_cast<long>(st.fl.size()); f++) {
        double peak = 0;
        for (long k = 0; k < nb; k++) peak = std::max<double>(peak, st.pw[f * nb + k]);
        std::vector<float> all, nz;
        for (long g = std::max(0L, f - 32); g <= std::min(nf - 1, f + 32); g++)
            for (long k = fb0; k <= fb1; k++) {
                all.push_back(st.pw[g * nb + k]);
                if (st.pw[g * nb + k] != 0.0f) nz.push_back(st.pw[g * nb + k]);
            }
        auto med = [](std::vector<float>& v) {
            if (v.empty()) return 0.0;
            std::nth_element(v.begin(), v.begin() + v.size() / 2, v.end());
            return v[v.size() / 2] / std::log(2.0);
        };
        const size_t na = all.size(), zeros = na - nz.size();
        const double a = med(all), b = med(nz);
        if (st.hit[f])
            printf("    frame %ld of %ld: zero share %.3f, floor all %.4g (peak +%.2f dB), floor without zeros %.4g (peak +%.2f dB), used %.4g\n",
                   f, nf, double(zeros) / na, a, 10 * std::log10(peak / a), b, 10 * std::log10(peak / b), st.fl[f]);
    }
}

static void decode_both(const Samples& s, Mode m, const std::string& text) {
    RxConfig cfg; cfg.sample_rate = 48000; cfg.mode = m;
    std::ofstream sink;
    std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
    std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
    m75::last_rx() = m75::RxOut();
    const DecodeResult w = decode(s, cfg);
    const long we = m75::last_rx().excised_frames;
    m75::last_rx() = m75::RxOut();
    ModemRX rx(cfg); rx.start();
    for (size_t i = 0; i < s.size(); i += 997)
        rx.push_samples(Samples(s.begin() + i, s.begin() + std::min(s.size(), i + 997)));
    const DecodeResult p = rx.finish();
    const long pe = m75::last_rx().excised_frames;
    std::cout.rdbuf(o); std::cerr.rdbuf(e);
    printf("    whole: excised %ld exact %d eom %d; stream: excised %ld exact %d eom %d\n", we,
           std::string(w.data.begin(), w.data.end()) == text, w.eom_detected, pe,
           std::string(p.data.begin(), p.data.end()) == text, p.eom_detected);
}

int main(int argc, char** argv) {
    const int count = argc > 1 ? atoi(argv[1]) : 200;
    struct Case { const char* name; Mode m; int lead, tail; };
    const Case cases[] = {{"75S burst into zeros", Mode::M75_SHORT, 24000, 96000},
                          {"75S zeros into burst", Mode::M75_SHORT, 96000, 24000},
                          {"75L burst into zeros", Mode::M75_LONG, 24000, 96000}};
    for (const auto& c : cases) {
        const int n = c.m == Mode::M75_LONG ? count / 4 : count;
        int hits = 0;
        for (int i = 0; i < n; i++) {
            char text[32];
            snprintf(text, sizeof text, "EDGE %03d", i);
            const Samples s = make(c.m, text, c.lead, c.tail);
            std::vector<float> out; m75::ExciseStats ex;
            const bool hit = m75::excise(s, 48000, 1800, out, &ex);
            if (hit) {
                printf("%s, payload \"%s\": %ld hit frames, %zu samples\n", c.name, text, ex.hit_frames, s.size());
                floors(s);
                if (hits < 4) decode_both(s, c.m, text);
                hits++;
            }
        }
        printf("== %s: %d of %d payloads hit\n", c.name, hits, n);
    }
}

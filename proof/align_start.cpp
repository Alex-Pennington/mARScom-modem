// Temporary probe: the same for the zeros-into-burst edge.
// over payloads and alignments of the burst's end on the analysis hop.
#include "api/modem.h"
#include "m110a/m75_rx.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>
using namespace m110a;
using namespace m110a::api;

int main(int argc, char** argv) {
    const int payloads = argc > 1 ? atoi(argv[1]) : 8;
    for (int i = 0; i < payloads; i++) {
        char text[32];
        snprintf(text, sizeof text, "EDGE %03d", i);
        TxConfig t; t.mode = Mode::M75_SHORT; t.sample_rate = 48000; t.include_leading_symbols = false;
        ModemTX tx(t);
        const Samples a = tx.encode(std::vector<uint8_t>(text, text + 8)).value();
        if (i == 0) {
            size_t n = a.size();
            double pk = 0;
            for (float v : a) pk = std::max<double>(pk, std::fabs(v));
            printf("burst %zu samples, peak %.3f, last 480 max", n, pk);
            double l = 0;
            for (size_t j = n - 480; j < n; j++) l = std::max<double>(l, std::fabs(a[j]));
            printf(" %.3f\n", l);
        }
        for (int cut = 0; cut <= 24000; cut += 100)
            for (int lead = 0; lead < 1024; lead += 128) {
                Samples s(96000 + lead, 0.0f);
                s.insert(s.end(), a.begin() + cut, a.end());
                s.insert(s.end(), 24000, 0.0f);
                m75::ExciseState st; m75::ExciseStats ex; std::vector<float> out;
                m75::excise(s, 48000, 1800, out, &ex, m75::ExciseTuning(), &st, true);
                const long nf = st.spectra, nb = static_cast<long>(st.pw.size()) / nf;
                double best = -999; long bf = 0;
                for (long f = 0; f < static_cast<long>(st.fl.size()) && f < 200; f++) {
                    if (st.fl[f] <= 0) continue;
                    double pk = 0;
                    for (long k = 0; k < nb; k++) pk = std::max<double>(pk, st.pw[f * nb + k]);
                    const double r = 10 * std::log10(pk / st.fl[f]);
                    if (r > best) { best = r; bf = f; }
                }
                if (ex.hit_frames && bf < 200)
                    printf("payload %d cut %d lead %d: %ld hit, best %.2f dB at frame %ld of %ld\n", i, cut, lead,
                           ex.hit_frames, best, bf, nf);
                static double top[3] = {-999, -999, -999};
                top[0] = std::max(top[0], best);
                if (cut == 24000 && lead == 896) printf("payload %d: largest %.2f dB\n", i, top[0]);
            }
    }
}

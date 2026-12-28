// Temporary probe: decode chosen cuts of a 75S burst next to digital zeros.
// Args: quadruples of start_cut end_cut lead tail.
#include "api/modem.h"
#include "m110a/m75_rx.h"
#include <algorithm>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace m110a;
using namespace m110a::api;

int main(int argc, char** argv) {
    const std::string text = "EDGE 000";
    TxConfig t; t.mode = Mode::M75_SHORT; t.sample_rate = 48000; t.include_leading_symbols = false;
    ModemTX tx(t);
    const Samples a = tx.encode(std::vector<uint8_t>(text.begin(), text.end())).value();
    for (int q = 1; q + 3 < argc; q += 4) {
        Samples s(atoi(argv[q + 2]), 0.0f);
        s.insert(s.end(), a.begin() + atoi(argv[q]), a.end() - atoi(argv[q + 1]));
        s.insert(s.end(), atoi(argv[q + 3]), 0.0f);
        RxConfig cfg; cfg.sample_rate = 48000; cfg.mode = Mode::M75_SHORT;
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
        printf("cut %s/%s lead %s tail %s: whole excised %ld exact %d eom %d; stream excised %ld exact %d eom %d\n",
               argv[q], argv[q + 1], argv[q + 2], argv[q + 3], we,
               std::string(w.data.begin(), w.data.end()) == text, w.eom_detected, pe,
               std::string(p.data.begin(), p.data.end()) == text, p.eom_detected);
    }
}

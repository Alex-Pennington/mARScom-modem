/**
 * @file test_m75_stream_eom.cpp
 * @brief The streaming receiver hears the EOM of a 75 bps burst before finish().
 *
 * A 75 bps message is judged over all of it (the Walsh profile and the reliability checks are
 * message-wide), so the stream releases its blocks at finish(), and the caller reaches finish()
 * only when the burst has ended. ModemRX::eom_heard() says the EOM is decoded, read from each
 * interleaver block as it completes, so the caller can end the burst there. m110_lan closes the
 * burst --rx-gap after it; before, a 75 bps burst the correlator found closed by level, 2 s
 * after the signal, and its bytes went to the DTE then.
 *
 * Per mode (75S, 75L; 60 bytes; white noise at 10 dB and 0 dB in 3 kHz; 1 s before the signal
 * and 4 s after), streamed in 10 ms pieces:
 *   1. eom_heard() turns true no later than 0.2 s after the last sample of the signal;
 *   2. finish() over the audio up to 0.5 s after that point gives the payload, success, EOM;
 *   3. the same transmission cut off at half its data never reports it.
 * And for 600S: eom_heard() is false until the decode has ended at the EOM, then true.
 *
 * Run: test_m75_stream_eom            (exit 0 when every case passes)
 */

#include "api/modem.h"
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>

using namespace m110a::api;

static const float FS = 48000.0f;
static const size_t LEAD = static_cast<size_t>(1.0 * FS), TAIL = static_cast<size_t>(4.0 * FS);

static Samples in_noise(const Samples& sig, size_t keep, double snr_db, unsigned seed) {
    Samples s(LEAD + keep + TAIL, 0.0f);
    for (size_t i = 0; i < keep; i++) s[LEAD + i] = sig[i];
    double ps = 0;
    for (float v : sig) ps += static_cast<double>(v) * v;
    ps /= static_cast<double>(sig.size());
    const double sigma = std::sqrt(ps / std::pow(10.0, snr_db / 10.0) * (FS / 2) / 3000.0);
    std::mt19937 rng(seed);
    std::normal_distribution<float> n(0.0f, static_cast<float>(sigma));
    for (auto& v : s) v += n(rng);
    return s;
}

struct Heard {
    long at = -1;          // samples pushed when eom_heard() turned true, -1: never
    bool early = false;    // true before the receiver had finished: not just finish()'s verdict
    DecodeResult fin;
    std::vector<uint8_t> bytes;
};

/// Stream rx in 10 ms pieces. stop_after >= 0: end the burst that many samples after the EOM is heard.
static Heard stream(const Samples& rx, long stop_after) {
    Heard h;
    RxConfig rc;
    rc.sample_rate = FS;
    rc.mode = Mode::AUTO;
    rc.equalizer = Equalizer::MMSE;
    std::ofstream sink;
    std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
    std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
    ModemRX srx(rc);
    srx.start();
    const size_t piece = 480;
    for (size_t i = 0; i < rx.size(); i += piece) {
        const size_t n = std::min(piece, rx.size() - i);
        srx.push_samples(Samples(rx.begin() + static_cast<long>(i), rx.begin() + static_cast<long>(i + n)));
        if (h.at < 0 && srx.eom_heard()) {
            h.at = static_cast<long>(i + n);
            h.early = srx.state() == RxState::RECEIVING;
        }
        if (h.at >= 0 && stop_after >= 0 && static_cast<long>(i + n) >= h.at + stop_after) break;
    }
    h.fin = srx.finish();
    for (auto& b : srx.take_blocks()) h.bytes.insert(h.bytes.end(), b.data.begin(), b.data.end());
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    return h;
}

static int check(bool ok, const char* what, const char* tag) {
    if (!ok) printf("%-10s %s ... FAIL\n", tag, what);
    return ok ? 0 : 1;
}

int main() {
    struct Case { Mode mode; const char* tag; double snr_db; };
    const Case cases[] = {{Mode::M75_SHORT, "75S +10", 10.0}, {Mode::M75_SHORT, "75S 0", 0.0},
                          {Mode::M75_LONG, "75L +10", 10.0}, {Mode::M75_LONG, "75L 0", 0.0}};
    std::vector<uint8_t> data(60);
    std::mt19937 rng(7);
    for (auto& b : data) b = static_cast<uint8_t>(rng());
    int failed = 0;
    for (const auto& c : cases) {
        TxConfig tcfg;
        tcfg.mode = c.mode;
        tcfg.sample_rate = FS;
        auto enc = ModemTX(tcfg).encode(data);
        if (!enc.ok()) { printf("%-10s encode failed ... FAIL\n", c.tag); failed++; continue; }
        const Samples& sig = enc.value();
        const long end = static_cast<long>(LEAD + sig.size());
        const Samples rx = in_noise(sig, sig.size(), c.snr_db, 11);
        int f = 0;
        const Heard h = stream(rx, static_cast<long>(0.5 * FS));
        f += check(h.at >= 0 && h.early, "the EOM is heard while the burst streams", c.tag);
        f += check(h.at >= 0 && h.at <= end + static_cast<long>(0.2 * FS), "heard within 0.2 s of the signal's end", c.tag);
        f += check(h.fin.success && h.fin.eom_sequence && h.fin.data == data && h.bytes == data,
                   "ended 0.5 s after it: the payload, success, EOM", c.tag);
        const Heard cut = stream(in_noise(sig, sig.size() / 2, c.snr_db, 11), -1);
        f += check(cut.at < 0 && !cut.fin.eom_sequence, "cut off at half the data: no EOM heard", c.tag);
        printf("%-10s EOM heard %+.2f s from the signal's end; %zu bytes%s\n", c.tag,
               h.at >= 0 ? static_cast<double>(h.at - end) / FS : 0.0, h.bytes.size(), f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    {
        // Another rate: eom_heard() is the end of the decode at the EOM
        TxConfig tcfg;
        tcfg.mode = Mode::M600_SHORT;
        tcfg.sample_rate = FS;
        auto enc = ModemTX(tcfg).encode(data);
        int f = 0;
        if (!enc.ok()) f++;
        else {
            const Heard h = stream(in_noise(enc.value(), enc.value().size(), 20.0, 11), -1);
            f += check(h.at >= 0 && !h.early, "600S: heard once the decode has ended at the EOM", "600S");
            f += check(h.fin.success && h.fin.eom_sequence && h.bytes == data, "600S: the payload, success, EOM", "600S");
        }
        printf("%-10s%s\n", "600S", f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

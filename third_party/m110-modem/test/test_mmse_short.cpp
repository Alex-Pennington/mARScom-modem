/**
 * @file test_mmse_short.cpp
 * @brief The MMSE turbo equaliser reads the short-interleaver coded modes (150S to 2400S).
 *
 * With Equalizer::MMSE, ModemRX gives 600S, 1200S and 2400S (RxConfig::mmse_short) and 150S and
 * 300S (RxConfig::mmse_repeat) to the MMSE turbo equaliser, as it gives the long-interleaver
 * modes. The DFE loses them in a 2-path fade (docs/m110a-poor-channel.md, Short interleaver).
 *
 * Fade: two paths 2 ms apart with gains cos and sin of a 0.5 Hz phase, so each path's gain passes
 * through zero and changes sign once a second while the other holds, and noise. A message of 8 s
 * (13 or 14 interleaver blocks of 0.6 s) is decoded whole (ModemRX::decode) and streamed in 10 ms
 * pieces. Checks, per mode:
 *   1. default configuration: the whole-record bytes and the streamed bytes are the payload,
 *      both verdicts are a success and the streamed EOM is found;
 *   2. with the mode's switch off the whole-record and the streamed bytes both carry bit errors
 *      (the DFE's reading, which the switch restores), and the whole-record bytes are those
 *      Equalizer::DFE decodes.
 *
 * Zero interleave: 600, 1200 and 2400 bps without interleaving share the short interleaver's D1/D2
 * (110C 5.3.2.3.4). The turbo equaliser deinterleaves inside its loop, so the receiver reads which
 * of the two the first block is before the first turbo block (ModemRX,
 * first_block_zero_interleave). A zero-interleave message through a 2-path channel the DFE holds
 * decodes exact, whole and streamed, with the default configuration.
 *
 * Run: test_mmse_short            (exit 0 when every case passes)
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

struct Case {
    Mode mode;
    const char* tag;
    size_t bytes;      // payload: 8 s of data
    double snr_db;     // in 3 kHz
    bool repeat;       // the mode's switch is mmse_repeat (150S, 300S), else mmse_short
    bool zero;         // sent with zero interleave, through the steady channel
};

static std::vector<uint8_t> payload(size_t n, unsigned seed) {
    std::mt19937 rng(seed);
    std::vector<uint8_t> v(n);
    for (auto& b : v) b = static_cast<uint8_t>(rng());
    return v;
}

/// Two paths 2 ms apart and noise. fade: the gains are cos and sin of a 0.5 Hz phase. Otherwise the
/// first path is 1 and the second 0.7 g(t), g between 0.15 and 1 (test_mmse_stream's channel).
static Samples channel(const Samples& sig, double snr_db, unsigned seed, bool fade) {
    const size_t lead = static_cast<size_t>(1.0 * FS), tail = static_cast<size_t>(3.0 * FS);
    const size_t d = static_cast<size_t>(2.0e-3 * FS);
    Samples s(lead + sig.size() + tail, 0.0f);
    for (size_t i = 0; i < sig.size(); i++) {
        const double t = static_cast<double>(i) / FS;
        double a = 1.0;
        double b = 0.7 * (0.575 + 0.275 * std::sin(2.0 * M_PI * 1.0 * t) * std::cos(2.0 * M_PI * 0.3 * t + 0.4) +
                          0.15 * std::sin(2.0 * M_PI * 0.3 * t));
        if (fade) {
            a = std::cos(2.0 * M_PI * 0.5 * t + 0.3);
            b = std::sin(2.0 * M_PI * 0.5 * t + 0.9);
        }
        s[lead + i] += static_cast<float>(a) * sig[i];
        if (lead + i + d < s.size()) s[lead + i + d] += static_cast<float>(b) * sig[i];
    }
    double ps = 0;
    for (float v : sig) ps += static_cast<double>(v) * v;
    ps /= static_cast<double>(sig.size());
    const double sigma = std::sqrt(ps / std::pow(10.0, snr_db / 10.0) * (FS / 2) / 3000.0);
    std::mt19937 rng(seed);
    std::normal_distribution<float> n(0.0f, static_cast<float>(sigma));
    for (auto& v : s) v += n(rng);
    return s;
}

/// Bits of got that differ from data, a missing byte counting as eight
static long bit_errors(const std::vector<uint8_t>& got, const std::vector<uint8_t>& data) {
    long n = 0;
    for (size_t i = 0; i < data.size(); i++) n += i < got.size() ? __builtin_popcount(got[i] ^ data[i]) : 8;
    return n;
}

struct Read {
    DecodeResult whole, fin;
    std::vector<uint8_t> streamed;
    bool eom = false;
};

static Read read(const Samples& rx, const RxConfig& rc) {
    Read r;
    std::ofstream sink;
    std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
    std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
    r.whole = decode(rx, rc);
    ModemRX srx(rc);
    srx.start();
    auto take = [&] {
        for (auto& b : srx.take_blocks()) {
            r.streamed.insert(r.streamed.end(), b.data.begin(), b.data.end());
            r.eom = r.eom || b.eom;
        }
    };
    const size_t piece = 480;
    for (size_t i = 0; i < rx.size(); i += piece) {
        const size_t n = std::min(piece, rx.size() - i);
        srx.push_samples(Samples(rx.begin() + static_cast<long>(i), rx.begin() + static_cast<long>(i + n)));
        take();
    }
    r.fin = srx.finish();
    take();
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    return r;
}

static int check(bool ok, const char* what, const char* tag) {
    if (!ok) printf("%-6s %s ... FAIL\n", tag, what);
    return ok ? 0 : 1;
}

int main() {
    const Case cases[] = {{Mode::M2400_SHORT, "2400S", 2400, 20.0, false, false},
                          {Mode::M1200_SHORT, "1200S", 1200, 14.0, false, false},
                          {Mode::M600_SHORT, "600S", 600, 10.0, false, false},
                          {Mode::M300_SHORT, "300S", 300, 8.0, true, false},
                          {Mode::M150_SHORT, "150S", 150, 6.0, true, false},
                          {Mode::M2400_SHORT, "2400Sz", 2400, 20.0, false, true},
                          {Mode::M1200_SHORT, "1200Sz", 1200, 14.0, false, true},
                          {Mode::M600_SHORT, "600Sz", 600, 10.0, false, true}};
    int failed = 0;
    for (const auto& c : cases) {
        TxConfig tcfg;
        tcfg.mode = c.mode;
        tcfg.sample_rate = FS;
        tcfg.zero_interleave = c.zero;
        const auto data = payload(c.bytes, 7);
        auto enc = ModemTX(tcfg).encode(data);
        if (!enc.ok()) { printf("%-6s encode failed ... FAIL\n", c.tag); failed++; continue; }
        const Samples rx = channel(enc.value(), c.snr_db, 11, !c.zero);

        RxConfig rc;
        rc.sample_rate = FS;
        rc.mode = Mode::AUTO;
        rc.equalizer = Equalizer::MMSE;
        const Read on = read(rx, rc);
        int f = 0;
        const long whole_err = bit_errors(on.whole.data, data), err = bit_errors(on.streamed, data);
        f += check(whole_err == 0 && on.whole.data.size() == data.size(), "whole-record bytes are the payload", c.tag);
        f += check(err == 0 && on.streamed.size() == data.size(), "streamed bytes are the payload", c.tag);
        f += check(on.whole.success && on.whole.eom_sequence, "whole-record verdict: success, EOM found", c.tag);
        f += check(on.fin.success && on.fin.eom_sequence && on.eom, "streamed verdict: success, EOM found", c.tag);
        printf("%-6s MMSE: bit errors whole %ld, streamed %ld\n", c.tag, whole_err, err);
        if (!c.zero) {
            RxConfig off = rc;
            (c.repeat ? off.mmse_repeat : off.mmse_short) = false;
            const Read dfe = read(rx, off);
            RxConfig plain = rc;
            plain.equalizer = Equalizer::DFE;
            std::ofstream sink;
            std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
            std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
            const DecodeResult d = decode(rx, plain);
            std::cout.rdbuf(o);
            std::cerr.rdbuf(e);
            const long dw = bit_errors(dfe.whole.data, data), ds = bit_errors(dfe.streamed, data);
            f += check(dw > 0 && ds > 0, "switched off, the fade is not decoded", c.tag);
            f += check(dfe.whole.data == d.data, "switched off, the bytes are the DFE's", c.tag);
            printf("%-6s switched off: bit errors whole %ld, streamed %ld\n", c.tag, dw, ds);
        }
        printf("%-6s%s\n", c.tag, f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

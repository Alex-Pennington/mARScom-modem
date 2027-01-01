/**
 * @file test_mmse_form.cpp
 * @brief The MMSE turbo equaliser's cheaper form delivers what the earlier form delivers.
 *
 * ModemRX reads the short-interleaver modes with the equaliser's cheaper form
 * (RxConfig::mmse_cheaper, m110a::mmse::Options::cheaper; docs/m110a-mmse-stream.md, Cost). It is
 * not the same arithmetic as the earlier form: at the edge of what either decodes, a message can
 * come out right with one and wrong with the other. This test holds the two against each other
 * on the same signals, streamed and whole:
 *   1. 600S, 1200S and 2400S through test_mmse_short's 2-path fade, well above the edge, two
 *      seeds each: every delivery is the payload with both forms;
 *   2. the same modes in white noise at the edge (about half the messages decode), eight seeds
 *      each: over the 24 messages the cheaper form delivers at most one fewer than the earlier
 *      form, streamed and whole, and at least a quarter of them, so the set stays at the edge;
 *   3. 600L, which keeps the earlier form: RxConfig::mmse_cheaper changes no byte and no quality.
 *
 * Run: test_mmse_form             (exit 0 when every case passes)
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

static std::vector<uint8_t> payload(size_t n, unsigned seed) {
    std::mt19937 rng(seed);
    std::vector<uint8_t> v(n);
    for (auto& b : v) b = static_cast<uint8_t>(rng());
    return v;
}

/// Two paths 2 ms apart, their gains cos and sin of a 0.5 Hz phase, and noise (test_mmse_short's fade).
/// steady: one path.
static Samples channel(const Samples& sig, double snr_db, unsigned seed, bool steady) {
    const size_t lead = static_cast<size_t>(1.0 * FS), tail = static_cast<size_t>(3.0 * FS);
    const size_t d = static_cast<size_t>(2.0e-3 * FS);
    Samples s(lead + sig.size() + tail, 0.0f);
    for (size_t i = 0; i < sig.size(); i++) {
        const double t = static_cast<double>(i) / FS;
        const double a = steady ? 1.0 : std::cos(2.0 * M_PI * 0.5 * t + 0.3);
        const double b = steady ? 0.0 : std::sin(2.0 * M_PI * 0.5 * t + 0.9);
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

struct Read {
    DecodeResult fin;
    std::vector<uint8_t> streamed;
    StreamSync sync;
    bool synced = false;
};

static Read stream(const Samples& rx, const RxConfig& rc) {
    Read r;
    std::ofstream sink;
    std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
    std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
    ModemRX srx(rc);
    srx.start();
    auto take = [&] {
        StreamSync sy;
        if (srx.take_sync(sy)) { r.sync = sy; r.synced = true; }
        for (auto& b : srx.take_blocks()) r.streamed.insert(r.streamed.end(), b.data.begin(), b.data.end());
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

static DecodeResult whole(const Samples& rx, const RxConfig& rc) {
    std::ofstream sink;
    std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
    std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
    const DecodeResult d = decode(rx, rc);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    return d;
}

// White noise in 3 kHz at which about half the messages of the mode decode
static const double EDGE600 = -1.0, EDGE1200 = 2.0, EDGE2400 = 6.0;

static int check(bool ok, const char* what, const char* tag) {
    if (!ok) printf("%-6s %s ... FAIL\n", tag, what);
    return ok ? 0 : 1;
}

struct Count { int stream = 0, whole = 0; };

/// Exact deliveries of one signal with the cheaper form (first) and the earlier one
static void both(const Samples& rx, const std::vector<uint8_t>& data, Count& cheap, Count& early) {
    RxConfig rc;
    rc.sample_rate = FS;
    rc.mode = Mode::AUTO;
    rc.equalizer = Equalizer::MMSE;
    RxConfig old = rc;
    old.mmse_cheaper = false;
    cheap.stream += stream(rx, rc).streamed == data;
    cheap.whole += whole(rx, rc).data == data;
    early.stream += stream(rx, old).streamed == data;
    early.whole += whole(rx, old).data == data;
}

int main() {
    int failed = 0;
    struct Case { Mode mode; const char* tag; double fade_db, edge_db; };
    const Case cases[] = {{Mode::M600_SHORT, "600S", 12.0, EDGE600}, {Mode::M1200_SHORT, "1200S", 16.0, EDGE1200},
                          {Mode::M2400_SHORT, "2400S", 20.0, EDGE2400}};
    const int fades = 2, edges = 8;
    Count cheap_edge, early_edge;
    for (const auto& c : cases) {
        TxConfig tcfg;
        tcfg.mode = c.mode;
        tcfg.sample_rate = FS;
        const auto data = payload(512, 7);
        auto enc = ModemTX(tcfg).encode(data);
        if (!enc.ok()) { printf("%-6s encode failed ... FAIL\n", c.tag); failed++; continue; }
        int f = 0;
        Count cheap, early;
        for (int s = 0; s < fades; s++) both(channel(enc.value(), c.fade_db, 11 + s, false), data, cheap, early);
        f += check(cheap.stream == fades && cheap.whole == fades, "fade: the cheaper form delivers the payload", c.tag);
        f += check(early.stream == fades && early.whole == fades, "fade: the earlier form delivers the payload", c.tag);
        Count ce, ee;
        for (int s = 0; s < edges; s++) both(channel(enc.value(), c.edge_db, 101 + s, true), data, ce, ee);
        printf("%-6s white noise %+.1f dB, %d messages: streamed %d cheaper, %d earlier; whole %d, %d%s\n", c.tag, c.edge_db,
               edges, ce.stream, ee.stream, ce.whole, ee.whole, f ? " ... FAIL" : " ... ok");
        cheap_edge.stream += ce.stream; cheap_edge.whole += ce.whole;
        early_edge.stream += ee.stream; early_edge.whole += ee.whole;
        failed += f;
    }
    {
        const int n = 3 * edges;
        int f = 0;
        f += check(cheap_edge.stream >= early_edge.stream - 1, "edge, streamed: at most one delivery fewer than the earlier form", "edge");
        f += check(cheap_edge.whole >= early_edge.whole - 1, "edge, whole: at most one delivery fewer than the earlier form", "edge");
        f += check(4 * early_edge.stream >= n && 4 * early_edge.stream <= 3 * n, "edge: a quarter to three quarters decode", "edge");
        printf("edge   %d messages: streamed %d cheaper, %d earlier; whole %d, %d%s\n", n, cheap_edge.stream, early_edge.stream,
               cheap_edge.whole, early_edge.whole, f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    {
        // 600L keeps the earlier form whatever RxConfig::mmse_cheaper says
        TxConfig tcfg;
        tcfg.mode = Mode::M600_LONG;
        tcfg.sample_rate = FS;
        const auto data = payload(600, 7);
        auto enc = ModemTX(tcfg).encode(data);
        int f = 0;
        if (!enc.ok()) f++;
        else {
            const Samples rx = channel(enc.value(), 10.0, 11, false);
            RxConfig rc;
            rc.sample_rate = FS;
            rc.mode = Mode::AUTO;
            rc.equalizer = Equalizer::MMSE;
            RxConfig old = rc;
            old.mmse_cheaper = false;
            const Read a = stream(rx, rc), b = stream(rx, old);
            const DecodeResult wa = whole(rx, rc), wb = whole(rx, old);
            f += check(a.streamed == data && a.streamed == b.streamed && a.fin.quality_db == b.fin.quality_db,
                       "streamed: the same bytes and quality either way", "600L");
            f += check(wa.data == wb.data && wa.quality_db == wb.quality_db, "whole: the same bytes and quality either way", "600L");
        }
        printf("600L  %s\n", f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

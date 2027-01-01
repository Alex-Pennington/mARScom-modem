/**
 * @file test_rx_trace.cpp
 * @brief RxConfig::trace attributes every decode to a path and an equaliser.
 *
 * The harness lines (docs/m110a-mmse-stream.md, Trace) said which decodes the turbo equaliser
 * made of a short-interleaver mode, and nothing for any other: a delivery without a `study`
 * line was a DFE decode, a decode of another mode, or a line lost. And a stream that fell back
 * to the whole-record decode wrote the file decoder's `study file` line with no reason.
 * `observer eq PATH EQ MODE FRAMES` is written by every decode that reaches an equaliser, and
 * `observer why WORD` with every fallback.
 *
 * Checks (stderr captured; clean audio):
 *   1. 2400S streamed: `observer eq block mmse M2400S 30`, `study block 2400 30`, no fallback;
 *   2. the same with RxConfig::mmse_short off: `observer eq block dfe M2400S 30`, no study line;
 *   3. the same with the coarse AFC off, which the stream does not follow: `observer fallback N`,
 *      `observer why config`, `observer eq file mmse M2400S 30`, `study file 2400 30`, and no
 *      `block` line;
 *   4. 600L decoded whole: `observer eq file mmse M600L 288`;
 *   5. 75S streamed: `observer eom N` while it streams, `observer eq block walsh M75NS 0`;
 *   6. trace off: nothing on stderr.
 *
 * Run: test_rx_trace            (exit 0 when every case passes)
 */

#include "api/modem.h"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>
#include <string>
#include <unistd.h>
#include <vector>

using namespace m110a::api;

static const float FS = 48000.0f;

static Samples burst(Mode mode, size_t bytes) {
    TxConfig tcfg;
    tcfg.mode = mode;
    tcfg.sample_rate = FS;
    std::vector<uint8_t> data(bytes);
    std::mt19937 rng(7);
    for (auto& b : data) b = static_cast<uint8_t>(rng());
    auto enc = ModemTX(tcfg).encode(data);
    if (!enc.ok()) { printf("encode failed ... FAIL\n"); std::exit(1); }
    Samples s(static_cast<size_t>(0.5 * FS), 0.0f);
    s.insert(s.end(), enc.value().begin(), enc.value().end());
    s.resize(s.size() + static_cast<size_t>(1.0 * FS), 0.0f);
    std::mt19937 nrng(3);
    std::normal_distribution<float> n(0.0f, 1e-3f);
    for (auto& v : s) v += n(nrng);
    return s;
}

/// Run `f` with stderr (the descriptor: the trace is written with stdio) captured
template <class F>
static std::string captured(F f) {
    char path[] = "/tmp/test_rx_trace_XXXXXX";
    const int fd = mkstemp(path);
    std::fflush(stderr);
    const int saved = dup(2);
    dup2(fd, 2);
    std::ofstream sink;
    std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
    std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
    f();
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    std::fflush(stderr);
    dup2(saved, 2);
    close(saved);
    close(fd);
    std::ifstream in(path);
    std::stringstream ss;
    ss << in.rdbuf();
    unlink(path);
    return ss.str();
}

static void stream(const Samples& rx, const RxConfig& rc) {
    ModemRX srx(rc);
    srx.start();
    const size_t piece = 480;
    for (size_t i = 0; i < rx.size(); i += piece) {
        const size_t n = std::min(piece, rx.size() - i);
        srx.push_samples(Samples(rx.begin() + static_cast<long>(i), rx.begin() + static_cast<long>(i + n)));
    }
    srx.finish();
}

/// Lines of `log` that are exactly `line`, or with prefix: that begin with it
static int count(const std::string& log, const std::string& line, bool prefix = false) {
    std::istringstream in(log);
    std::string s;
    int n = 0;
    while (std::getline(in, s)) n += prefix ? s.compare(0, line.size(), line) == 0 : s == line;
    return n;
}

static int check(bool ok, const char* what, const std::string& log) {
    printf("%s ... %s\n", what, ok ? "ok" : "FAIL");
    if (!ok) printf("---- stderr ----\n%s----\n", log.c_str());
    return ok ? 0 : 1;
}

int main() {
    RxConfig rc;
    rc.sample_rate = FS;
    rc.mode = Mode::AUTO;
    rc.equalizer = Equalizer::MMSE;
    rc.trace = true;
    const Samples s2400 = burst(Mode::M2400_SHORT, 600);
    int failed = 0;
    {
        const std::string log = captured([&] { stream(s2400, rc); });
        failed += check(count(log, "observer eq block mmse M2400S 30") == 1 && count(log, "study block 2400 30") >= 1 &&
                        count(log, "observer fallback", true) == 0 && count(log, "observer eq file", true) == 0,
                        "2400S streamed: block, mmse", log);
    }
    {
        RxConfig off = rc;
        off.mmse_short = false;
        const std::string log = captured([&] { stream(s2400, off); });
        failed += check(count(log, "observer eq block dfe M2400S 30") == 1 && count(log, "study", true) == 0 &&
                        count(log, "observer fallback", true) == 0,
                        "2400S streamed, mmse_short off: block, dfe, no study line", log);
    }
    {
        RxConfig fb = rc;
        fb.use_fft_coarse_afc = false;
        const std::string log = captured([&] { stream(s2400, fb); });
        failed += check(count(log, "observer fallback", true) == 1 && count(log, "observer why config") == 1 &&
                        count(log, "observer eq file mmse M2400S 30") >= 1 && count(log, "study file 2400 30") >= 1 &&
                        count(log, "observer eq block", true) == 0 && count(log, "study block", true) == 0,
                        "2400S, a stream that falls back: fallback, why, file, mmse", log);
    }
    {
        const Samples s600 = burst(Mode::M600_LONG, 300);
        const std::string log = captured([&] { decode(s600, rc); });
        failed += check(count(log, "observer eq file mmse M600L 288") >= 1 && count(log, "observer eq block", true) == 0,
                        "600L decoded whole: file, mmse", log);
    }
    const Samples s75 = burst(Mode::M75_SHORT, 30);
    {
        const std::string log = captured([&] { stream(s75, rc); });
        failed += check(count(log, "observer eq block walsh M75NS 0") == 1 && count(log, "observer eom ", true) == 1 &&
                        count(log, "observer fallback", true) == 0,
                        "75S streamed: block, walsh, the EOM heard", log);
    }
    {
        RxConfig quiet = rc;
        quiet.trace = false;
        const std::string log = captured([&] {
            stream(s2400, quiet);
            stream(s75, quiet);
            decode(s2400, quiet);
        });
        failed += check(log.empty(), "trace off: nothing on stderr", log);
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

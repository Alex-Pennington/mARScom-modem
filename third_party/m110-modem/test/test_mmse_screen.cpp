/**
 * @file test_mmse_screen.cpp
 * @brief RxConfig::mmse_short_wide, mmse_2400s_wide and mmse_short_six: span and passes of 600S, 1200S and 2400S.
 *
 * With Equalizer::MMSE, 600S, 1200S and 2400S take six equalise and decode passes of the MMSE turbo
 * equaliser (RxConfig::mmse_short_six; four with it off). With RxConfig::mmse_short_wide (off by
 * default) decode() keeps at least 14 taps either side of the cursor, as the block form of the
 * streaming receiver always does; without it, the span the start of the record gives. 2400S
 * has that span by default (RxConfig::mmse_2400s_wide, on by default). 150S and
 * 300S keep four passes and the span chosen (docs/m110a-poor-channel.md, Span and passes of 600S, 1200S and 2400S).
 * With RxConfig::mmse_budget the streaming receiver reads a burst with four passes where six cost
 * this host more than the budget and four do not (docs/m110a-mmse-stream.md, Budget).
 *
 * The passes and the span are read from the trace (`observer turbo PATH BPS PASSES BEFORE AFTER`),
 * on clean audio, where the span chosen is a few taps. Checks:
 *   1. 1200S, 600S decoded whole, default: 6 passes and a span under 14 on one side at
 *      least; with mmse_short_wide on: 6 passes, 14 or more taps either side; with mmse_short_six
 *      off: 4 passes and the span chosen. 2400S: 14 or more taps either side in all three, and
 *      the span chosen with mmse_2400s_wide off. The bytes are the payload every time.
 *   2. the same streamed: 6 passes and the wide span with or without mmse_short_wide; 4 passes
 *      with mmse_short_six off; the sync reports the passes.
 *   3. 300S, whole and streamed: 4 passes whatever the switches, and whole a span under 14.
 *   4. 2400S streamed with a budget between the cost measured with four passes and with six: read
 *      with the turbo equaliser and four passes, the cost reported is the four-pass one, and the
 *      bytes and quality are those of mmse_short_six off without a budget. Twice the six-pass
 *      cost: six passes. A budget no host meets: over budget, no passes. (Skipped with a note if
 *      this host measures six passes within 10% of four: the budgets are set from the costs
 *      measured here.)
 *   5. Equalizer::DFE: no turbo line, the sync reports no passes.
 *
 * Run: test_mmse_screen           (exit 0 when every case passes)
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

static std::vector<uint8_t> payload(size_t n) {
    std::mt19937 rng(7);
    std::vector<uint8_t> v(n);
    for (auto& b : v) b = static_cast<uint8_t>(rng());
    return v;
}

static Samples burst(Mode mode, const std::vector<uint8_t>& data) {
    TxConfig tcfg;
    tcfg.mode = mode;
    tcfg.sample_rate = FS;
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
    char path[] = "/tmp/test_mmse_screen_XXXXXX";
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

struct Turbo {
    int lines = 0, passes = 0, before = 0, after = 0;
    bool wide() const { return before >= 14 && after >= 14; }
};

/// The `observer turbo PATH BPS ...` lines of a trace: how many, and the last one's fields
static Turbo turbo(const std::string& log, const char* path, int bps) {
    Turbo t;
    std::istringstream in(log);
    std::string s;
    const std::string head = std::string("observer turbo ") + path + " " + std::to_string(bps) + " ";
    while (std::getline(in, s)) {
        if (s.compare(0, head.size(), head) != 0) continue;
        if (std::sscanf(s.c_str() + head.size(), "%d %d %d", &t.passes, &t.before, &t.after) == 3) t.lines++;
    }
    return t;
}

struct Read {
    DecodeResult fin;
    std::vector<uint8_t> streamed;
    StreamSync sync;
    std::string log;
};

static Read stream(const Samples& rx, const RxConfig& rc) {
    Read r;
    r.log = captured([&] {
        ModemRX srx(rc);
        srx.start();
        auto take = [&] {
            StreamSync sy;
            if (srx.take_sync(sy)) r.sync = sy;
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
    });
    return r;
}

static int check(bool ok, const char* what, const char* tag, const std::string& log = std::string()) {
    if (!ok) {
        printf("%-6s %s ... FAIL\n", tag, what);
        if (!log.empty()) printf("---- stderr ----\n%s----\n", log.c_str());
    }
    return ok ? 0 : 1;
}

int main() {
    int failed = 0;
    RxConfig rc;
    rc.sample_rate = FS;
    rc.mode = Mode::AUTO;
    rc.equalizer = Equalizer::MMSE;
    rc.trace = true;
    RxConfig wide = rc, four = rc, narrow = rc;
    wide.mmse_short_wide = true;
    four.mmse_short_six = false;
    narrow.mmse_2400s_wide = false;

    struct Case { Mode mode; const char* tag; int bps; size_t bytes; bool screened; };
    const Case cases[] = {{Mode::M2400_SHORT, "2400S", 2400, 900, true},
                          {Mode::M1200_SHORT, "1200S", 1200, 450, true},
                          {Mode::M600_SHORT, "600S", 600, 225, true},
                          {Mode::M300_SHORT, "300S", 300, 110, false}};
    Samples s2400;
    std::vector<uint8_t> d2400;
    for (const auto& c : cases) {
        const auto data = payload(c.bytes);
        const Samples rx = burst(c.mode, data);
        if (c.mode == Mode::M2400_SHORT) { s2400 = rx; d2400 = data; }
        int f = 0;
        const RxConfig* cfgs[] = {&rc, &wide, &four, &narrow};
        const char* names[] = {"default", "mmse_short_wide on", "mmse_short_six off", "mmse_2400s_wide off"};
        for (int i = 0; i < 4; i++) {
            DecodeResult d;
            const std::string wlog = captured([&] { d = decode(rx, *cfgs[i]); });
            const Turbo w = turbo(wlog, "file", c.bps);
            const Read s = stream(rx, *cfgs[i]);
            const Turbo b = turbo(s.log, "block", c.bps);
            const int want = c.screened && i != 2 ? 6 : 4;
            const bool want_wide = c.screened && (i == 1 || (c.mode == Mode::M2400_SHORT && i != 3));
            std::string what = std::string(names[i]) + ": whole, " + std::to_string(want) + " passes, span " +
                               (want_wide ? "14 or more either side" : "as chosen");
            f += check(w.lines >= 1 && w.passes == want && w.wide() == want_wide, what.c_str(), c.tag, wlog);
            what = std::string(names[i]) + ": streamed, " + std::to_string(want) + " passes, the block form's span";
            f += check(b.lines == 1 && b.passes == want && b.wide() && s.sync.mmse_passes == want, what.c_str(), c.tag, s.log);
            what = std::string(names[i]) + ": the bytes are the payload, whole and streamed";
            f += check(d.data == data && d.success && s.streamed == data && s.fin.success, what.c_str(), c.tag);
            printf("%-6s %-20s whole %d passes, %d + 1 + %d taps; streamed %d passes, %d + 1 + %d taps\n", c.tag, names[i],
                   w.passes, w.before, w.after, b.passes, b.before, b.after);
        }
        printf("%-6s%s\n", c.tag, f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    {
        // the budget takes the six passes before it takes the turbo equaliser
        int f = 0;
        double c6 = ModemRX::mmse_stream_cost(Mode::M2400_SHORT, false, 6), c4 = ModemRX::mmse_stream_cost(Mode::M2400_SHORT, false, 4);
        for (int i = 0; i < 3; i++) {
            c6 = ModemRX::mmse_stream_cost(Mode::M2400_SHORT, true, 6);
            c4 = ModemRX::mmse_stream_cost(Mode::M2400_SHORT, true, 4);
        }
        f += check(c4 > 0 && c6 > 0 && ModemRX::mmse_stream_cost(Mode::M2400_SHORT) == c6, "a cost with four passes and with six; six by default", "budget");
        f += check(ModemRX::mmse_stream_cost(Mode::M300_SHORT, false, 6) == ModemRX::mmse_stream_cost(Mode::M300_SHORT, false, 4) &&
                   ModemRX::mmse_stream_cost(Mode::M300_SHORT) == ModemRX::mmse_stream_cost(Mode::M600_SHORT, false, 4),
                   "300S: four passes whatever is asked, the cost of 600S with four", "budget");
        printf("budget 2400S costs %.4f s per second of signal with four passes, %.4f with six on this host\n", c4, c6);
        const Read plain = stream(s2400, four);
        RxConfig none = rc;
        none.mmse_budget = 1e-12;
        const Read shed = stream(s2400, none);
        f += check(shed.sync.mmse_over_budget && shed.sync.mmse_passes == 0 && shed.sync.mmse_cost == c4 &&
                   turbo(shed.log, "block", 2400).lines == 0,
                   "a budget no host meets: over budget, no passes, the four-pass cost reported", "budget", shed.log);
        RxConfig all = rc;
        all.mmse_budget = 2.0 * c6;
        const Read kept = stream(s2400, all);
        f += check(!kept.sync.mmse_over_budget && kept.sync.mmse_passes == 6 && kept.sync.mmse_cost == c6 &&
                   turbo(kept.log, "block", 2400).passes == 6, "twice the six-pass cost: six passes", "budget", kept.log);
        if (c6 > 1.1 * c4) {
            RxConfig mid = rc;
            mid.mmse_budget = 0.5 * (c4 + c6);
            const Read r = stream(s2400, mid);
            f += check(!r.sync.mmse_over_budget && r.sync.mmse_passes == 4 && r.sync.mmse_cost == c4 &&
                       turbo(r.log, "block", 2400).passes == 4,
                       "between the two costs: the turbo equaliser with four passes", "budget", r.log);
            f += check(r.streamed == plain.streamed && r.streamed == d2400 && r.fin.quality_db == plain.fin.quality_db,
                       "between the two costs: the bytes and quality of mmse_short_six off", "budget");
            RxConfig mid4 = four;
            mid4.mmse_budget = mid.mmse_budget;
            const Read q = stream(s2400, mid4);
            f += check(!q.sync.mmse_over_budget && q.sync.mmse_passes == 4 && q.sync.mmse_cost == c4,
                       "mmse_short_six off: four passes, within the same budget", "budget", q.log);
        } else {
            printf("budget six passes measured within 10%% of four on this host: the budget between them is not tried\n");
        }
        printf("budget%s\n", f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    {
        RxConfig dfe = rc;
        dfe.equalizer = Equalizer::DFE;
        const Read r = stream(s2400, dfe);
        const int f = check(r.log.find("observer turbo") == std::string::npos && r.sync.mmse_passes == 0 && r.streamed == d2400,
                            "Equalizer::DFE: no turbo line, no passes", "dfe", r.log);
        printf("dfe   %s\n", f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

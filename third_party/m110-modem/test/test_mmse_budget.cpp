/**
 * @file test_mmse_budget.cpp
 * @brief RxConfig::mmse_budget: a host too slow for the turbo equaliser reads the burst with the DFE.
 *
 * The streaming receiver measures what the MMSE turbo equaliser's block form costs on this host
 * (ModemRX::mmse_stream_cost, seconds of computing per second of signal) and, with a budget set,
 * reads a burst with it only where the cost is within the budget. The choice is made once, when the
 * preamble has named the mode, and holds for the burst (docs/m110a-mmse-stream.md, Budget).
 *
 * No check depends on how fast this host is: the budgets are far under and far over any cost, or
 * set from the cost measured here.
 * The measurement is of the calling thread's computing time. It is first made here with four busy
 * threads to every core of the host, where the clock would read it about five times too dear, and
 * then again with the host as it was: the first must be within 2.5 times the second, and asking
 * again never raises the cost.
 * A 2400S and a 600S message of 8 s through test_mmse_short's 2-path fade, streamed in 10 ms pieces:
 *   1. no budget (the default): the turbo equaliser reads it, the bytes are the payload, and the
 *      sync reports no cost;
 *   2. a budget no host meets: the sync reports the burst over budget and the cost measured, and
 *      the streamed bytes and verdict are exactly those of Equalizer::DFE, from the first block to the
 *      last; decode(), which has no budget, still returns the payload;
 *   3. a budget every host meets: the turbo equaliser reads it, the bytes are those of 1, and the
 *      sync reports the cost;
 *   4. twice the cost measured: as 3; half of the cost with four passes (which the budget tries
 *      before the DFE where the mode takes six: test_mmse_screen): as 2;
 *   5. a negative budget: as 2, with nothing measured.
 * A 600L message: a budget no host meets leaves it with the turbo equaliser (the long-interleaver
 * modes have no cost and no positive budget concerns them); a negative budget gives it to the DFE.
 * And: the cost is positive for the short-interleaver modes the turbo equaliser reads, the same when
 * read again (measured once per frame format and number of passes), and 0 for the long ones, 75 bps and 4800 bps; a 4800S burst is never
 * over budget.
 *
 * Run: test_mmse_budget           (exit 0 when every case passes)
 */

#include "api/modem.h"
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <atomic>
#include <random>
#include <thread>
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

static int check(bool ok, const char* what, const char* tag) {
    if (!ok) printf("%-6s %s ... FAIL\n", tag, what);
    return ok ? 0 : 1;
}

int main() {
    int failed = 0;
    {
        int f = 0;
        // the first measurement of each format on a host with every core taken four times over
        std::atomic<bool> stop{false};
        std::vector<std::thread> busy;
        const unsigned cores = std::max(1u, std::thread::hardware_concurrency());
        for (unsigned i = 0; i < 4 * cores; i++)
            busy.emplace_back([&stop] { volatile unsigned x = 0; while (!stop.load(std::memory_order_relaxed)) x = x + 1; });
        const double b24 = ModemRX::mmse_stream_cost(Mode::M2400_SHORT), b6 = ModemRX::mmse_stream_cost(Mode::M600_SHORT);
        stop = true;
        for (auto& t : busy) t.join();
        double c24 = b24, c6 = b6;
        for (int i = 0; i < 3; i++) {
            const double a24 = ModemRX::mmse_stream_cost(Mode::M2400_SHORT, true), a6 = ModemRX::mmse_stream_cost(Mode::M600_SHORT, true);
            f += check(a24 <= c24 && a6 <= c6, "measured again: never dearer", "cost");
            c24 = a24;
            c6 = a6;
        }
        printf("cost   on a busy host 2400 bps %.3f, 150 to 1200 bps %.3f\n", b24, b6);
        f += check(b24 <= 2.5 * c24 && b6 <= 2.5 * c6, "a busy host measures within 2.5 times an idle one", "cost");
        f += check(c24 > 0 && c6 > 0, "the turbo equaliser's short modes have a cost", "cost");
        // 150S and 300S share the frame format of 600S and 1200S and take four passes where those take six
        const double c1 = ModemRX::mmse_stream_cost(Mode::M150_SHORT);
        f += check(c24 == ModemRX::mmse_stream_cost(Mode::M2400_SHORT) && c6 == ModemRX::mmse_stream_cost(Mode::M1200_SHORT) &&
                   c1 > 0 && c1 == ModemRX::mmse_stream_cost(Mode::M300_SHORT) &&
                   c1 == ModemRX::mmse_stream_cost(Mode::M600_SHORT, false, 4),
                   "measured once per frame format and number of passes", "cost");
        f += check(ModemRX::mmse_stream_cost(Mode::M75_SHORT) == 0 && ModemRX::mmse_stream_cost(Mode::M4800_SHORT) == 0 &&
                   ModemRX::mmse_stream_cost(Mode::M600_LONG) == 0 && ModemRX::mmse_stream_cost(Mode::M2400_LONG) == 0,
                   "no cost for the long modes, 75 bps and 4800 bps", "cost");
        printf("cost   2400 bps %.3f, 150 to 1200 bps %.3f s per second of signal on this host%s\n", c24, c6,
               f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    struct Case { Mode mode; const char* tag; size_t bytes; double snr_db; };
    const Case cases[] = {{Mode::M2400_SHORT, "2400S", 2400, 20.0}, {Mode::M600_SHORT, "600S", 600, 12.0}};
    for (const auto& c : cases) {
        TxConfig tcfg;
        tcfg.mode = c.mode;
        tcfg.sample_rate = FS;
        const auto data = payload(c.bytes, 7);
        auto enc = ModemTX(tcfg).encode(data);
        if (!enc.ok()) { printf("%-6s encode failed ... FAIL\n", c.tag); failed++; continue; }
        const Samples rx = channel(enc.value(), c.snr_db, 11, false);
        RxConfig rc;
        rc.sample_rate = FS;
        rc.mode = Mode::AUTO;
        rc.equalizer = Equalizer::MMSE;
        RxConfig dfe = rc;
        dfe.equalizer = Equalizer::DFE;
        int f = 0;
        const Read turbo = stream(rx, rc), plain = stream(rx, dfe);
        f += check(turbo.synced && !turbo.sync.mmse_over_budget && turbo.sync.mmse_cost == 0,
                   "no budget: nothing measured, not over", c.tag);
        f += check(turbo.streamed == data && turbo.fin.success, "no budget: the bytes are the payload", c.tag);
        f += check(plain.streamed != turbo.streamed || plain.fin.quality_db != turbo.fin.quality_db,
                   "the DFE reads it differently", c.tag);

        RxConfig none = rc;
        none.mmse_budget = 1e-12;
        const Read shed = stream(rx, none);
        f += check(shed.synced && shed.sync.mmse_over_budget && shed.sync.mmse_cost > 0,
                   "a budget no host meets: over budget, with the cost", c.tag);
        f += check(shed.streamed == plain.streamed && shed.fin.data == plain.fin.data &&
                   shed.fin.success == plain.fin.success && shed.fin.quality_db == plain.fin.quality_db,
                   "over budget: the DFE's bytes and verdict", c.tag);
        f += check(whole(rx, none).data == data, "decode() has no budget", c.tag);

        RxConfig all = rc;
        all.mmse_budget = 1e12;
        const Read kept = stream(rx, all);
        f += check(kept.synced && !kept.sync.mmse_over_budget && kept.sync.mmse_cost > 0,
                   "a budget every host meets: within, with the cost", c.tag);
        f += check(kept.streamed == turbo.streamed && kept.fin.quality_db == turbo.fin.quality_db,
                   "within budget: the turbo equaliser's bytes", c.tag);

        // the cost of the mode's six passes, and of the four the budget falls back to before the DFE
        // (test_mmse_screen has the budget between the two)
        const double cost = ModemRX::mmse_stream_cost(c.mode), cost4 = ModemRX::mmse_stream_cost(c.mode, false, 4);
        RxConfig twice = rc, half = rc;
        twice.mmse_budget = 2.0 * cost;
        half.mmse_budget = 0.5 * cost4;
        const Read fits = stream(rx, twice), slow = stream(rx, half);
        f += check(!fits.sync.mmse_over_budget && fits.sync.mmse_cost == cost && fits.streamed == turbo.streamed,
                   "twice the cost measured: the turbo equaliser's bytes", c.tag);
        f += check(slow.sync.mmse_over_budget && slow.sync.mmse_cost == cost4 && slow.streamed == plain.streamed,
                   "half the cost measured with four passes: the DFE's bytes", c.tag);

        RxConfig never = rc;
        never.mmse_budget = -1.0;
        const Read off = stream(rx, never);
        f += check(off.sync.mmse_over_budget && off.sync.mmse_cost == 0 && off.streamed == plain.streamed,
                   "negative budget: the DFE's bytes, nothing measured", c.tag);
        printf("%-6s%s\n", c.tag, f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    {
        // 600L: no positive budget takes a long-interleaver mode from the turbo equaliser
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
            RxConfig dfe = rc, none = rc, never = rc;
            dfe.equalizer = Equalizer::DFE;
            none.mmse_budget = 1e-12;
            never.mmse_budget = -1.0;
            const Read turbo = stream(rx, rc), plain = stream(rx, dfe), kept = stream(rx, none), off = stream(rx, never);
            f += check(turbo.streamed == data && turbo.fin.success, "no budget: the bytes are the payload", "600L");
            f += check(kept.synced && !kept.sync.mmse_over_budget && kept.sync.mmse_cost == 0 &&
                       kept.streamed == turbo.streamed && kept.fin.quality_db == turbo.fin.quality_db,
                       "a budget no host meets: still the turbo equaliser's bytes", "600L");
            f += check(off.sync.mmse_over_budget && off.streamed == plain.streamed && off.fin.quality_db == plain.fin.quality_db &&
                       off.fin.quality_db != turbo.fin.quality_db, "negative budget: the DFE's bytes and quality", "600L");
        }
        printf("600L  %s\n", f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    {
        // 4800S: Equalizer::MMSE reads it with the uncoded equaliser, which the budget does not concern
        TxConfig tcfg;
        tcfg.mode = Mode::M4800_SHORT;
        tcfg.sample_rate = FS;
        const auto data = payload(1200, 7);
        auto enc = ModemTX(tcfg).encode(data);
        int f = 0;
        if (!enc.ok()) f++;
        else {
            const Samples rx = channel(enc.value(), 30.0, 11, true);
            RxConfig rc;
            rc.sample_rate = FS;
            rc.mode = Mode::AUTO;
            rc.equalizer = Equalizer::MMSE;
            const Read ref = stream(rx, rc);
            rc.mmse_budget = 1e-12;
            const Read r = stream(rx, rc);
            f += check(r.synced && !r.sync.mmse_over_budget && r.sync.mmse_cost == 0, "not the turbo equaliser's: never over", "4800S");
            f += check(r.streamed == ref.streamed && r.streamed == data, "the same bytes with a budget", "4800S");
        }
        printf("%-6s%s\n", "4800S", f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

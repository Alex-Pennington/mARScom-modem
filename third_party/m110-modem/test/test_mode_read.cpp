/**
 * @file test_mode_read.cpp
 * @brief AUTO mode decision on the 2-path 5 ms 5 Hz channel: a weak D1/D2 read of a faded
 *        preamble frame must not name a mode (src/m110a/mode_read.h, docs/m110a-poor-channel.md,
 *        "AUTO mode read", issue #31).
 *
 * 150L through Watterson paths at 0 and 5 ms, 5 Hz fading bandwidth, 5 dB in 3 kHz (the
 * conformance row 110A-150L-2f-5ms-5hz), seeds 100 and up. The receiver is handed the audio from
 * a late preamble frame (a chain that restarts after a fade does that); that frame's own D1/D2 read
 * is a pair of the mode table other than 150L, from correlations under 0.60. Before mode_read.h the
 * decode took that mode (4800S, 1200H) and ran the whole record as it. Each case must read 150L or no
 * mode, never another.
 *
 * The streaming decode is also handed a read of the preamble made before its own
 * (RxConfig::heard, as m110_lan's burst finder makes one; issue #68 of the parent repo). Where the
 * two differ, the mode must come from the one the preamble frames support.
 *
 * Run: test_mode_read                 (exit 0 when every case passes)
 *      test_mode_read --scan          (prints the seed/frame pairs that read a wrong pair)
 */

#include "api/modem.h"
#include "channel/appe_channel.h"
#include "m110a/brain_decoder.h"
#include "m110a/mode_read.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>

using namespace m110a::api;

static const int FS = 48000;
static const long FRAME = static_cast<long>(0.2 * FS);  // one preamble frame, 480 symbols
static int passed = 0, failed = 0;

static void expect(const char* name, bool ok) {
    std::printf("%-72s %s\n", name, ok ? "PASS" : "FAIL");
    (ok ? passed : failed)++;
}

struct Tx { Samples x; long s0; };

/// ModemTX 150L with EOM; s0 is the first sample above a hundredth of the peak (the preamble's start)
static Tx transmit() {
    std::mt19937 rng(7);
    std::vector<uint8_t> data(40);
    for (auto& b : data) b = static_cast<uint8_t>(rng() & 0xff);
    TxConfig t;
    t.mode = Mode::M150_LONG;
    t.sample_rate = static_cast<float>(FS);
    auto r = ModemTX(t).encode(data);
    Tx tx;
    if (!r.ok()) return tx;
    tx.x = r.value();
    float peak = 0.0f;
    for (float v : tx.x) peak = std::max(peak, std::fabs(v));
    tx.s0 = 0;
    while (tx.s0 < static_cast<long>(tx.x.size()) && std::fabs(tx.x[static_cast<size_t>(tx.s0)]) < 0.01f * peak) tx.s0++;
    return tx;
}

/// The channel of the row: paths at 0 and 5 ms, 5 Hz, 5 dB in 3 kHz
static Samples channel(const Samples& x, unsigned seed) {
    appe::Config c;
    c.paths = {{0.0, 0.0, 5.0, 0.0}, {5.0, 0.0, 5.0, 0.0}};
    c.snr_db = 5.0;
    c.noise_bw_hz = 3000.0;
    c.seed = seed;
    std::vector<double> in(x.begin(), x.end());
    appe::Stats st;
    std::vector<double> y = appe::apply(in, FS, c, st);
    double p = 0;
    for (double v : y) p += v * v;
    const double g = 0.1 / std::sqrt(p / std::max<size_t>(1, y.size()));  // 0.1 rms, ModemTX's level
    Samples out(y.size());
    for (size_t i = 0; i < y.size(); i++) out[i] = static_cast<float>(y[i] * g);
    return out;
}

/// The D1/D2 read of the preamble frame at s0 + frame * FRAME, as the AUTO pass reads it
static m110a::BrainDecodeResult read_frame(const Samples& y, long s0, int frame) {
    m110a::BrainDecoderConfig cfg;
    cfg.sample_rate = static_cast<float>(FS);
    cfg.carrier_freq = 1800.0f;
    cfg.baud_rate = 2400.0f;
    const RxConfig rc;
    cfg.freq_search_range = rc.freq_search_range;
    cfg.freq_search_step = 0.5f;
    cfg.use_fft_coarse_afc = rc.use_fft_coarse_afc;
    cfg.coarse_search_range = rc.coarse_search_range;
    cfg.fine_search_range = rc.fine_search_range;
    const long at = std::max(0L, s0 + frame * FRAME - FRAME / 4);
    Samples w(y.begin() + at, y.end());
    const size_t cut = m110a::BrainDecoder(m110a::BrainDecoderConfig()).first_preamble_cut(w);
    Samples w2(w.begin() + static_cast<long>(cut), w.end());
    return m110a::BrainDecoder(cfg).decode(w2, true);
}

static bool wrong_weak(const m110a::BrainDecodeResult& r) {
    return r.preamble_found && r.correlation >= 0.5f && r.mode_name != "UNKNOWN" && r.mode_name != "M150L" &&
           m110a::mode_read_weak(r.d1_corr, r.d2_corr);
}

static DecodeResult quiet_decode(const Samples& s) {
    RxConfig cfg;
    cfg.sample_rate = static_cast<float>(FS);
    cfg.mode = Mode::AUTO;
    std::ofstream sink;
    std::streambuf* out = std::cout.rdbuf(sink.rdbuf());
    std::streambuf* err = std::cerr.rdbuf(sink.rdbuf());
    DecodeResult r = decode(s, cfg);
    std::cout.rdbuf(out);
    std::cerr.rdbuf(err);
    return r;
}

/// The mode the streaming decode reports for s, handed the pair d1,d2 read at sample `at`
static Mode stream_mode(const Samples& s, Mode heard, int d1, int d2, long at) {
    RxConfig cfg;
    cfg.sample_rate = static_cast<float>(FS);
    cfg.mode = Mode::AUTO;
    cfg.heard = {heard, d1, d2, static_cast<size_t>(at)};
    std::ofstream sink;
    std::streambuf* out = std::cout.rdbuf(sink.rdbuf());
    std::streambuf* err = std::cerr.rdbuf(sink.rdbuf());
    ModemRX rx(cfg);
    rx.start();
    rx.push_samples(s);
    rx.finish();
    StreamSync sy;
    const bool synced = rx.take_sync(sy);
    std::cout.rdbuf(out);
    std::cerr.rdbuf(err);
    return synced ? sy.mode : Mode::AUTO;
}

/// ModemTX audio of 40 bytes in mode m, the same bytes for every mode, without leading symbols: the
/// preamble's first frame starts at FRAME0 in every mode
static const long FRAME0 = 0;
static Samples modulate(Mode m) {
    std::vector<uint8_t> data(40, 0x55);
    TxConfig t;
    t.mode = m;
    t.sample_rate = static_cast<float>(FS);
    t.include_leading_symbols = false;
    auto r = ModemTX(t).encode(data);
    return r.ok() ? r.value() : Samples();
}

/// Two reads that differ: the decoder's frame and the frames after it decide between them
static void differing_reads(const Tx& tx) {
    char name[96];
    auto say = [&](const char* what, Mode got) {
        std::snprintf(name, sizeof name, "%s: 150L (reads %s)", what, mode_name(got).c_str());
        expect(name, got == Mode::M150_LONG);
    };
    // a faded first frame that reads 2400S weakly; the finder read 150L
    say("decoder's frame weak and wrong, the finder right",
        stream_mode(channel(tx.x, 124), Mode::M150_LONG, 5, 4, tx.s0));
    const Samples clean = modulate(Mode::M150_LONG);
    say("finder wrong, the decoder right", stream_mode(clean, Mode::M2400_LONG, 4, 4, FRAME0));

    // Caught at the last preamble frame: one frame to weigh, on which the decoder's own pair is
    // always the best
    const long last = FRAME0 + 23 * FRAME;
    const long lead = FRAME / 4;
    const Samples tail(clean.begin() + (last - lead), clean.end());
    say("one frame left, clear: the decoder's", stream_mode(tail, Mode::M2400_LONG, 4, 4, lead));
    // that frame's D1 and D2 (up to symbol 352, the count after them unchanged) as four modes'
    // patterns summed: 2400L's the strongest, at a correlation under 0.6
    const struct { Mode m; float w; } mix[] = {{Mode::M2400_LONG, 0.28f}, {Mode::M600_SHORT, 0.24f},
                                               {Mode::M4800_SHORT, 0.24f}};
    Samples weak = tail;
    for (long i = 0; i < 352 * 20; i++) weak[static_cast<size_t>(lead + i)] *= 0.24f;
    for (const auto& m : mix) {
        const Samples x = modulate(m.m);
        for (long i = 0; i < 352 * 20; i++)
            weak[static_cast<size_t>(lead + i)] += m.w * x[static_cast<size_t>(FRAME0 + i)];
    }
    say("one frame left, weak: the finder's", stream_mode(weak, Mode::M150_LONG, 5, 4, lead));
    const Mode alone = stream_mode(weak, Mode::AUTO, -1, -1, lead);
    std::snprintf(name, sizeof name, "that frame by itself is another mode (reads %s)", mode_name(alone).c_str());
    expect(name, alone != Mode::M150_LONG && alone != Mode::AUTO);
}

struct Case { unsigned seed; int frame; };
// Found by --scan: the frame read at s0 + frame * 0.2 s names another pair of the table, weakly
static const Case CASES[] = {
    {100, 16},  // M1200S D1=6 (0.338) D2=5 (0.256)
    {124, 0},   // M2400S D1=6 (0.248) D2=4 (0.243)
    {108, 17},  // M600H D1=5 (0.405) D2=7 (0.182)
};

int main(int argc, char** argv) {
    const Tx tx = transmit();
    if (tx.x.empty()) { std::printf("transmit failed\n"); return 1; }
    if (argc >= 2 && std::strcmp(argv[1], "--scan") == 0) {
        for (unsigned seed = 100; seed < 130; seed++) {
            const Samples y = channel(tx.x, seed);
            for (int f = 0; f < 22; f++) {
                const m110a::BrainDecodeResult r = read_frame(y, tx.s0, f);
                if (wrong_weak(r))
                    std::printf("{%u, %d},  // %s D1=%d (%.3f) D2=%d (%.3f)\n", seed, f, r.mode_name.c_str(), r.d1,
                                r.d1_corr, r.d2, r.d2_corr);
            }
        }
        return 0;
    }

    std::printf("test_mode_read: 150L, 0/5 ms, 5 Hz, 5 dB: a weak D1/D2 read is no mode\n");
    // the reliability rule itself
    expect("0.64/0.68 (a clean 150L frame on this channel) is reliable", !m110a::mode_read_weak(0.635f, 0.682f));
    expect("0.39/0.24 (the 1200H read) is weak", m110a::mode_read_weak(0.388f, 0.244f));
    expect("a weak read is confirmed by the same pair at 0.5 and over",
           m110a::mode_read_confirms(5, 4, 5, 4, 0.52f, 0.71f));
    expect("not by another pair, nor by the same pair under 0.5",
           !m110a::mode_read_confirms(5, 4, 7, 6, 0.9f, 0.9f) && !m110a::mode_read_confirms(5, 4, 5, 4, 0.52f, 0.45f));

    for (const Case& c : CASES) {
        char name[96];
        const Samples y = channel(tx.x, c.seed);
        const m110a::BrainDecodeResult r = read_frame(y, tx.s0, c.frame);
        std::snprintf(name, sizeof name, "seed %u frame %d: the frame's own read is a wrong pair, weak (%s)", c.seed,
                      c.frame, r.mode_name.c_str());
        expect(name, wrong_weak(r));
        const long at = std::max(0L, tx.s0 + c.frame * FRAME - FRAME / 4);
        const DecodeResult d = quiet_decode(Samples(y.begin() + at, y.end()));
        std::snprintf(name, sizeof name, "seed %u frame %d: AUTO names 150L or no mode (reads %s)", c.seed, c.frame,
                      mode_name(d.mode).c_str());
        expect(name, d.mode == Mode::M150_LONG || d.mode == Mode::AUTO);
    }
    differing_reads(tx);
    std::printf("Passed: %d  Failed: %d\n", passed, failed);
    return failed == 0 ? 0 : 1;
}

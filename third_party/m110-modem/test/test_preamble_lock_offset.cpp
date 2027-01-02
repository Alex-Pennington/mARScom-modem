/**
 * @file test_preamble_lock_offset.cpp
 * @brief The preamble lock does not depend on the sample a buffer starts at (issue #49).
 *
 *   test_preamble_lock_offset                       single-path AWGN, serial modes, 0-15 dB
 *   test_preamble_lock_offset --wav W --expect F    a burst from tests/test_preamble_lock_offset.py
 *
 * AWGN (no arguments, self-contained): ModemTX of 300S, 600L, 1200L, 2400L and 2400S through white
 * noise at 0, 5, 10 and 15 dB in 3 kHz. The lock BrainDecoder takes on the buffer ModemRX cuts is
 * compared with the one it takes with multipath_acq off: where the single-path search finds the
 * preamble, the start, the correlation and the carrier phase must be the same and the lock not
 * multipath (one path must never switch to the rake).
 *
 * --wav: a 48 kHz WAV of a 2-path fading burst (row 110D-600L-2f-2ms-1hz through m110d_chan), F the
 * bytes sent. The audio is cut 0..19 samples from the front (one symbol is 20) and, each time,
 * ModemRX's own cut is locked with BrainDecoder: the lock, its mode and (every 4 samples) the
 * decoded bytes of decode() (MMSE, AUTO, as m110_lan's burst decode) must be the same whatever the
 * offset. A burst through which the single-path lock is taken on main at one offset and the
 * multipath lock at the next fails here on main.
 *
 * Exit 0 when every check passes.
 */

#include "api/modem.h"
#include "m110a/brain_decoder.h"
#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <string>
#include <vector>

using namespace m110a::api;
using m110a::BrainDecodeResult;
using m110a::BrainDecoder;
using m110a::BrainDecoderConfig;

static const float FS = 48000.0f;
static int passed = 0, failed = 0;

static void check(bool ok, const char* fmt, ...) __attribute__((format(printf, 2, 3)));
static void check(bool ok, const char* fmt, ...) {
    char buf[300];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    printf("%s ... %s\n", buf, ok ? "PASS" : "FAIL");
    fflush(stdout);
    (ok ? passed : failed)++;
}

static Samples tx(Mode mode, const std::vector<uint8_t>& data) {
    TxConfig t;
    t.mode = mode;
    t.sample_rate = FS;
    auto r = ModemTX(t).encode(data);
    return r.ok() ? r.value() : Samples();
}

static Samples noisy(const Samples& s, float snr_db, unsigned seed) {
    double acc = 0;
    for (float x : s) acc += static_cast<double>(x) * x;
    const float rms = s.empty() ? 0.0f : static_cast<float>(std::sqrt(acc / s.size()));
    const float sigma = rms * std::sqrt(8.0f / std::pow(10.0f, snr_db / 10.0f));
    std::mt19937 rng(seed);
    std::normal_distribution<float> n(0.0f, sigma);
    Samples y;
    for (size_t i = 0, k = static_cast<size_t>(0.3f * FS); i < k; i++) y.push_back(n(rng));
    for (float v : s) y.push_back(v + n(rng));
    for (size_t i = 0, k = static_cast<size_t>(1.0f * FS); i < k; i++) y.push_back(n(rng));
    return y;
}

/// The lock on the buffer ModemRX's cut leaves, and where that is in the input
struct Lock {
    BrainDecodeResult r;
    long abs_start = 0;
};

static Lock lock_of(const Samples& buf, bool multipath_acq) {
    BrainDecoderConfig c;
    c.sample_rate = FS;
    c.multipath_acq = multipath_acq;
    const size_t cut = BrainDecoder(c).first_preamble_cut(buf);
    Samples s(buf.begin() + cut, buf.end());
    Lock l;
    l.r = BrainDecoder(c).decode(s, true);
    l.abs_start = static_cast<long>(cut) + l.r.start_sample;
    return l;
}

static int awgn() {
    const struct { Mode m; const char* tag; } modes[] = {{Mode::M300_SHORT, "300S"}, {Mode::M600_LONG, "600L"},
                                                        {Mode::M1200_LONG, "1200L"}, {Mode::M2400_LONG, "2400L"},
                                                        {Mode::M2400_SHORT, "2400S"}};
    std::vector<uint8_t> data(48);
    std::mt19937 g(7);
    for (auto& b : data) b = static_cast<uint8_t>(g() & 0xff);
    for (const auto& md : modes) {
        const Samples clean = tx(md.m, data);
        for (float snr : {0.0f, 5.0f, 10.0f, 15.0f}) {
            const Samples buf = noisy(clean, snr, 11);
            const Lock base = lock_of(buf, false), now = lock_of(buf, true);
            if (!base.r.preamble_found) {
                printf("%s %.0f dB: no single-path lock on the baseline (multipath fallback, unchanged code path)\n",
                       md.tag, snr);
                continue;
            }
            check(now.r.preamble_found && !now.r.multipath && now.abs_start == base.abs_start &&
                      now.r.correlation == base.r.correlation && now.r.phase_offset == base.r.phase_offset,
                  "%s %4.0f dB: single-path lock kept (start %ld, corr %.3f, multipath %d)", md.tag, snr,
                  now.abs_start, now.r.correlation, now.r.multipath ? 1 : 0);
        }
    }
    return failed ? 1 : 0;
}

static int fading(const char* wav, const char* expect_path) {
    float fs = 0;
    auto w = load_wav(wav, &fs);
    if (!w.ok() || std::fabs(fs - FS) > 1) { printf("cannot read %s as 48 kHz\n", wav); return 2; }
    std::ifstream f(expect_path, std::ios::binary);
    std::vector<uint8_t> expect((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
    const Samples all = w.value();
    Lock ref;
    bool have_ref = false;
    for (int off = 0; off < 20; off++) {
        const Samples buf(all.begin() + off, all.end());
        const Lock l = lock_of(buf, true);
        const long abs_start = static_cast<long>(off) + l.abs_start;
        if (!have_ref) { ref = l; ref.abs_start = abs_start; have_ref = true; }
        check(l.r.preamble_found && l.r.multipath == ref.r.multipath && l.r.mode_name == ref.r.mode_name &&
                  std::labs(abs_start - ref.abs_start) <= 10,
              "%s: %2d samples cut: lock %s, multipath %d, start %ld (offset 0: %ld), corr %.3f", wav, off,
              l.r.mode_name.c_str(), l.r.multipath ? 1 : 0, abs_start, ref.abs_start, l.r.correlation);
        if (off % 4) continue;
        RxConfig rc;
        rc.sample_rate = FS;
        rc.mode = Mode::AUTO;
        rc.equalizer = Equalizer::MMSE;
        std::ofstream sink;
        std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
        std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());
        const DecodeResult d = decode(buf, rc);
        std::cout.rdbuf(o);
        std::cerr.rdbuf(e);
        check(d.success && d.data.size() >= expect.size() &&
                  std::equal(expect.begin(), expect.end(), d.data.begin()),
              "%s: %2d samples cut: decode success %d, %zu bytes (sent %zu), q %.1f dB", wav, off,
              d.success ? 1 : 0, d.data.size(), expect.size(), d.quality_db);
    }
    printf("%d passed, %d failed\n", passed, failed);
    return failed ? 1 : 0;
}

int main(int argc, char** argv) {
    const char *wav = nullptr, *expect = nullptr;
    for (int i = 1; i + 1 < argc; i++) {
        if (!strcmp(argv[i], "--wav")) wav = argv[i + 1];
        if (!strcmp(argv[i], "--expect")) expect = argv[i + 1];
    }
    int rc = (wav && expect) ? fading(wav, expect) : awgn();
    if (!(wav && expect)) printf("%d passed, %d failed\n", passed, failed);
    return rc;
}

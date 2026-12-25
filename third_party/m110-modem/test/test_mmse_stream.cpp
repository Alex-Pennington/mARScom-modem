/**
 * @file test_mmse_stream.cpp
 * @brief The MMSE turbo equaliser decodes block by block in the streaming receiver (#47).
 *
 * ModemRX with Equalizer::MMSE reads the coded modes from 150 to 2400 bps (600L, 1200L, 2400L, and of
 * the short interleaver 2400S and 150S here; test_mmse_short has them all in a fade the DFE loses)
 * as the whole-record decode does, but
 * decodes interleaver block n once its frames and the channel fit's lookahead have arrived, and
 * hands each block on as it is decoded (MIL-STD-188-110D A.5.1.2.8.2.2: "sent directly to the DTE
 * as it is decoded"; STANAG 4539 Annex B 4.5.5.1). For each mode, a message of several blocks goes
 * through a 2-path channel (0.7 relative gain, 2 ms, the second path faded by 1 Hz and 0.3 Hz sinusoids
 * of its gain) and noise, and is decoded
 *   - whole (ModemRX::decode), and
 *   - streamed in 10 ms pieces (start, push_samples, take_blocks, finish).
 * Checks, per mode:
 *   1. the streamed bytes equal the whole-record bytes and the payload;
 *   2. every block but the last is reported while the audio is still being pushed, the first
 *      one interleaver block and the channel fit's lookahead after the data starts (the stream's own
 *      delay), the next a block after it;
 *   3. the streamed EOM is found, the last record carries it and the verdict is a success;
 *
 * Uncoded 4800 bps (110A 5.3.2) takes the probe-fitted MMSE equaliser the same way (#34): the same
 * checks, with its short preamble and 0.6 s block.
 *
 * The last case is a path switch: two paths 2 ms apart take turns, one all but gone while the other
 * holds. A data grid that follows the stronger path moves 4.75 symbols at every turn, under a
 * channel fit that runs over several frames; the block equaliser's taps span both paths, so the
 * stream keeps its grid (DataGrid::absorb_jumps). The whole-record decode keeps following and does not
 * decode this channel, so the streamed bytes are checked against the payload only.
 *
 * Run: test_mmse_stream            (exit 0 when every case passes)
 */

#include "api/modem.h"
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>

using namespace m110a::api;

static const float FS = 48000.0f;

struct Case {
    Mode mode;
    const char* tag;
    size_t bytes;       // payload
    double block_s;     // the interleaver block, seconds (4.8 s: the long interleaver of 110A 5.3.2.3.4)
    double snr_db;      // in 3 kHz
    double delay_ms;    // the second path's delay
    bool early_faded;   // the first (undelayed) path is faded out through the first window, then up
    double preamble_s = 4.8;
    double behind = 0;  // blocks a record may be behind the one block of the turbo equaliser
    bool switching = false;  // the two paths take turns
};

static std::vector<uint8_t> payload(size_t n, unsigned seed) {
    std::mt19937 rng(seed);
    std::vector<uint8_t> v(n);
    for (auto& b : v) b = static_cast<uint8_t>(rng());
    return v;
}

/// Two paths: 1 and 0.7 g(t) at delay_ms (2 ms, or 5 ms with the first path faded early), g(t) between 0.15 and 1 (a 1 Hz and a 0.3 Hz sinusoid), then noise.
static Samples channel(const Samples& sig, double snr_db, unsigned seed, double delay_ms, bool early_faded,
                       bool switching) {
    const size_t lead = static_cast<size_t>(1.0 * FS), tail = static_cast<size_t>(3.0 * FS);
    const size_t d = static_cast<size_t>(delay_ms * 1e-3 * FS);
    Samples s(lead + sig.size() + tail, 0.0f);
    for (size_t i = 0; i < sig.size(); i++) {
        const double t = static_cast<double>(i) / FS;
        const double g = 0.575 + 0.275 * std::sin(2.0 * M_PI * 1.0 * t) * std::cos(2.0 * M_PI * 0.3 * t + 0.4) +
                         0.15 * std::sin(2.0 * M_PI * 0.3 * t);
        // early_faded: the first path is 3% until 10 s into the audio (the 4.8 s preamble and the whole first
        // block: the first window sees only the delayed path), then 1 within 1 s. The
        // whole-record span reads 20 s and holds both paths (a 5 ms path: 110A Table XX, the longest)
        const double g0 = !early_faded ? 1.0 : (t < 10.0 ? 0.03 : (t < 11.0 ? 0.03 + 0.97 * (t - 10.0) : 1.0));
        double a = g0, b = 0.7 * g;
        if (switching && t > 6.0) {  // after the preamble and the first probes: 0.4 s on each path
            const double w = std::max(0.0, std::min(1.0, 0.5 + 4.0 * std::sin(2.0 * M_PI * 1.25 * t)));
            a = 0.03 + 0.97 * w;
            b = 0.03 + 0.97 * (1.0 - w);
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

static int check(bool ok, const char* what, const char* tag) {
    if (!ok) printf("%-5s %s ... FAIL\n", tag, what);
    return ok ? 0 : 1;
}

int main() {
    const Case cases[] = {{Mode::M2400_LONG, "2400L", 4800, 4.8, 18.0, 2.0, false},
                          {Mode::M1200_LONG, "1200L", 2400, 4.8, 14.0, 2.0, false},
                          {Mode::M600_LONG, "600L", 1200, 4.8, 10.0, 2.0, false},
                          // 5 ms, the first path faded through the first window (the span is chosen there)
                          {Mode::M2400_LONG, "2400L5", 4800, 4.8, 30.0, 5.0, true},
                          {Mode::M600_LONG, "600L5", 1200, 4.8, 20.0, 5.0, true},
                          {Mode::M4800_SHORT, "4800S", 3600, 0.6, 30.0, 2.0, false, 0.6, 1.0},
                          // the short interleaver: a block of 0.6 s after a preamble of 0.6 s
                          {Mode::M2400_SHORT, "2400S", 1800, 0.6, 18.0, 2.0, false, 0.6},
                          {Mode::M150_SHORT, "150S", 120, 0.6, 6.0, 2.0, false, 0.6},
                          {Mode::M2400_LONG, "2400Lsw", 4800, 4.8, 30.0, 2.0, false, 4.8, 0, true}};
    int failed = 0;
    for (const auto& c : cases) {
        TxConfig tcfg;
        tcfg.mode = c.mode;
        tcfg.sample_rate = FS;
        const auto data = payload(c.bytes, 7);
        auto enc = ModemTX(tcfg).encode(data);
        if (!enc.ok()) { printf("%-5s encode failed ... FAIL\n", c.tag); failed++; continue; }
        const Samples rx = channel(enc.value(), c.snr_db, 11, c.delay_ms, c.early_faded, c.switching);

        RxConfig rc;
        rc.sample_rate = FS;
        rc.mode = Mode::AUTO;
        rc.equalizer = Equalizer::MMSE;
        std::ofstream sink;
        std::streambuf* o = std::cout.rdbuf(sink.rdbuf());
        std::streambuf* e = std::cerr.rdbuf(sink.rdbuf());

        const DecodeResult whole = decode(rx, rc);

        ModemRX srx(rc);
        srx.start();
        std::vector<uint8_t> got;
        std::vector<size_t> at;   // samples pushed when each record arrived
        bool eom = false, last = false;
        const size_t piece = 480;
        size_t pushed = 0;
        for (size_t i = 0; i < rx.size(); i += piece) {
            const size_t n = std::min(piece, rx.size() - i);
            srx.push_samples(Samples(rx.begin() + static_cast<long>(i), rx.begin() + static_cast<long>(i + n)));
            pushed += n;
            for (auto& b : srx.take_blocks()) {
                got.insert(got.end(), b.data.begin(), b.data.end());
                at.push_back(pushed);
                eom = eom || b.eom;
                last = last || b.last;
            }
        }
        const size_t pushed_all = pushed;
        const DecodeResult fin = srx.finish();
        for (auto& b : srx.take_blocks()) {
            got.insert(got.end(), b.data.begin(), b.data.end());
            at.push_back(pushed_all + 1);
            eom = eom || b.eom;
            last = last || b.last;
        }
        std::cout.rdbuf(o);
        std::cerr.rdbuf(e);

        int f = 0;
        // uncoded 4800 bps has no code to make a faded record exact: the table rows' line, BER 1e-3
        const long most = c.mode == Mode::M4800_SHORT ? static_cast<long>(data.size() * 8 / 1000) : 0;
        const long whole_err = bit_errors(whole.data, data), err = bit_errors(got, data);
        printf("%-5s bit errors: whole %ld, streamed %ld (at most %ld)\n", c.tag, whole_err, err, most);
        if (!c.switching) f += check(whole_err <= most, "whole-record bytes are the payload", c.tag);
        f += check(err <= most && got.size() == data.size(), "streamed bytes are the payload", c.tag);
        if (!c.switching && most == 0)
            f += check(got == whole.data, "streamed bytes equal the whole-record bytes", c.tag);
        f += check(eom && last, "the last record carries the EOM", c.tag);
        f += check(fin.success && fin.eom_sequence, "verdict: success, EOM found", c.tag);
        f += check(at.size() >= 3, "at least three records", c.tag);
        if (at.size() >= 3) {
            // Block by block: record 0 arrives within one interleaver block and the channel fit's
            // lookahead of the data's start (lead 1 s, the 4.8 s preamble of the long interleaver), record 1
            // one block later, and all but the last before the audio ends.
            const double preamble_s = c.preamble_s, behind = c.behind * c.block_s;
            f += check(at[at.size() - 2] < pushed_all, "records are delivered while the audio is pushed", c.tag);
            f += check(static_cast<double>(at[0]) / FS < 1.0 + preamble_s + c.block_s + behind + 1.0,
                       "record 0 is out within one block and the lookahead", c.tag);
            f += check(static_cast<double>(at[1]) / FS < 1.0 + preamble_s + 2 * c.block_s + behind + 1.0,
                       "record 1 is out one block later", c.tag);
        }
        printf("%-5s whole %zu B, streamed %zu B in %zu records (first at %.1f s, last but one at %.1f s of %.1f s)%s\n",
               c.tag, whole.data.size(), got.size(), at.size(),
               at.empty() ? 0.0 : static_cast<double>(at[0]) / FS,
               at.size() < 2 ? 0.0 : static_cast<double>(at[at.size() - 2]) / FS,
               static_cast<double>(pushed_all) / FS, f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

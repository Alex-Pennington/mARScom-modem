/**
 * @file test_mmse_gate.cpp
 * @brief The gate of 600S, 1200S and 2400S under the MMSE turbo equaliser follows the SNR down.
 *
 * The turbo equaliser holds the noise of its filter to at most 0.2 of the received power. Under
 * about 5 dB in 3 kHz its own frame noise (mmse::Result::frame_noise) therefore reads a floor:
 * 1200S in white noise at 0 dB read 3.5 dB and up with half the bits wrong, and decodes with bit
 * errors at 1 and 2 dB read 4.9 dB and up, most of them a success. For these modes the gate reads
 * the frame noise with the residual of the channel fit in the bound's place
 * (mmse::Result::frame_noise_fit) and thresholds set on that reading (ModemRX, mmse_fit_gate;
 * docs/m110a-poor-channel.md, Quality gate of the short interleaver).
 *
 * A message in white noise, decoded whole (ModemRX::decode) and streamed in 10 ms pieces, with the
 * default configuration. Es/N0 is about the SNR in 3 kHz plus 1 dB (2400 symbols/s).
 *   1. Under the SNR the mode decodes at (600S at -2 and -1.5 dB, 1200S at 0 and 1 dB, 2400S at 5 dB;
 *      seeds 1 to 4): quality_db is at most 2.5 dB over the SNR, whole and streamed; no decode
 *      with a bit error is a success, and no streamed record passes; most of the decodes carry
 *      bit errors (the cases test what they are meant to).
 *   2. Over it (600S at 1 dB, 1200S at 4 dB, 2400S at 10 dB; seeds 1 to 3): the bytes are the
 *      payload and both verdicts are a success with the EOM found.
 *
 * Run: test_mmse_gate            (exit 0 when every case passes)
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

/// 1 s of silence before the signal and 3 s after, and white noise at snr_db in 3 kHz
static Samples noisy(const Samples& sig, double snr_db, unsigned seed) {
    const size_t lead = static_cast<size_t>(1.0 * FS), tail = static_cast<size_t>(3.0 * FS);
    Samples s(lead + sig.size() + tail, 0.0f);
    std::copy(sig.begin(), sig.end(), s.begin() + static_cast<long>(lead));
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
    return n + 8 * static_cast<long>(got.size() > data.size() ? got.size() - data.size() : 0);
}

struct Read {
    DecodeResult whole, fin;
    std::vector<uint8_t> streamed;
    bool eom = false;
    bool any_pass = false;   // a streamed record with bytes passed the gate
    bool all_pass = true;    // every streamed record did
};

static Read read(const Samples& rx) {
    RxConfig rc;
    rc.sample_rate = FS;
    rc.mode = Mode::AUTO;
    rc.equalizer = Equalizer::MMSE;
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
            if (!b.data.empty() && b.passes) r.any_pass = true;
            if (!b.passes) r.all_pass = false;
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

static int failed = 0;
static void check(bool ok, const char* tag, double snr, unsigned seed, const char* what) {
    if (ok) return;
    printf("%-5s %+.0f dB seed %u: %s ... FAIL\n", tag, snr, seed, what);
    failed++;
}

struct Case {
    Mode mode;
    const char* tag;
    size_t bytes;        // payload: 4 s of data
    double under[2];     // SNRs in 3 kHz under the one the mode decodes at (the second may repeat the first)
    double over;         // an SNR it decodes at with margin
};

int main() {
    const Case cases[] = {{Mode::M600_SHORT, "600S", 300, {-2.0, -1.5}, 1.0},
                          {Mode::M1200_SHORT, "1200S", 600, {0.0, 1.0}, 4.0},
                          {Mode::M2400_SHORT, "2400S", 1200, {5.0, 5.0}, 10.0}};
    for (const auto& c : cases) {
        TxConfig tcfg;
        tcfg.mode = c.mode;
        tcfg.sample_rate = FS;
        int wrong = 0, read_n = 0;
        for (int k = 0; k < 2; k++) {
            if (k == 1 && c.under[1] == c.under[0]) break;
            const double snr = c.under[k];
            for (unsigned seed = 1; seed <= 4; seed++) {
                const auto data = payload(c.bytes, 40 + seed);
                auto enc = ModemTX(tcfg).encode(data);
                if (!enc.ok()) { check(false, c.tag, snr, seed, "encode"); continue; }
                const Read r = read(noisy(enc.value(), snr, 100 * seed + static_cast<unsigned>(k)));
                const long we = bit_errors(r.whole.data, data), se = bit_errors(r.streamed, data);
                printf("%-5s %+.0f dB seed %u: whole %ld bit errors, success=%d, quality %.1f dB (threshold %.1f); "
                       "streamed %ld bit errors, success=%d, quality %.1f dB\n", c.tag, snr, seed, we,
                       r.whole.success, r.whole.quality_db, r.whole.quality_threshold_db, se, r.fin.success,
                       r.fin.quality_db);
                read_n += 2;
                wrong += (we > 0) + (se > 0);
                // a decode that found no data has no reading
                if (!r.whole.data.empty())
                    check(r.whole.quality_db <= snr + 2.5, c.tag, snr, seed, "whole: quality_db at most 2.5 dB over the SNR");
                if (!r.streamed.empty())
                    check(r.fin.quality_db <= snr + 2.5, c.tag, snr, seed, "streamed: quality_db at most 2.5 dB over the SNR");
                check(we == 0 || !r.whole.success, c.tag, snr, seed, "whole: bit errors, so no success");
                check(se == 0 || !r.fin.success, c.tag, snr, seed, "streamed: bit errors, so no success");
                check(se == 0 || !r.any_pass, c.tag, snr, seed, "streamed: bit errors, so no record passes the gate");
            }
        }
        check(2 * wrong > read_n, c.tag, c.under[0], 0, "most decodes under the mode's SNR carry bit errors");
        for (unsigned seed = 1; seed <= 3; seed++) {
            const auto data = payload(c.bytes, 60 + seed);
            auto enc = ModemTX(tcfg).encode(data);
            if (!enc.ok()) { check(false, c.tag, c.over, seed, "encode"); continue; }
            const Read r = read(noisy(enc.value(), c.over, 200 * seed));
            printf("%-5s %+.0f dB seed %u: whole success=%d, quality %.1f dB, worst block %.1f dB (threshold %.2f); "
                   "streamed success=%d\n", c.tag, c.over, seed, r.whole.success, r.whole.quality_db,
                   r.whole.block_quality_min_db, r.whole.block_quality_threshold_db, r.fin.success);
            check(r.whole.data == data && r.streamed == data, c.tag, c.over, seed, "the bytes are the payload, whole and streamed");
            check(r.whole.success && r.whole.eom_sequence, c.tag, c.over, seed, "whole: success, EOM found");
            check(r.fin.success && r.fin.eom_sequence && r.eom && r.all_pass, c.tag, c.over, seed,
                  "streamed: success, EOM found, every record passes");
        }
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

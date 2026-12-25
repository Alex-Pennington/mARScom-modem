/**
 * @file test_mmse_gate.cpp
 * @brief The gate of 600S, 1200S and 2400S under the MMSE turbo equaliser: it follows the SNR down,
 *        refuses a decode the decoder itself doubts, and passes an exact decode at the SNR the mode
 *        decodes at.
 *
 * The turbo equaliser holds the noise of its filter to at most 0.2 of the received power. Under
 * about 5 dB in 3 kHz its own frame noise (mmse::Result::frame_noise) therefore reads a floor:
 * 1200S in white noise at 0 dB read 3.5 dB and up with half the bits wrong, and decodes with bit
 * errors at 1 and 2 dB read 4.9 dB and up, most of them a success. For these modes the gate reads
 * the frame noise with the residual of the channel fit in the bound's place
 * (mmse::Result::frame_noise_fit). One step of SNR over that, a decode carries an error event of a
 * few bits in some messages and reads the noise of an exact one; there the gate reads the bits
 * the decoder doubts (DecodeResult::block_bit_doubt, from mmse::Result::info_llr). ModemRX,
 * mmse_fit_gate; docs/m110a-poor-channel.md, Quality gate of the short interleaver.
 *
 * A message in white noise, decoded whole (ModemRX::decode) and streamed in 10 ms pieces, with the
 * default configuration. The SNR is the signal's mean power over the noise in 3 kHz; the readings
 * of the study's signals at a nominal SNR are those of this test about 0.5 dB lower.
 *   1. Under the SNR the mode decodes at (600S at -2 and -1.5 dB, 1200S at 0 and 1 dB, 2400S at 5 dB;
 *      seeds 1 to 4): quality_db is at most 2.5 dB over the SNR, whole and streamed; no decode
 *      with a bit error is a success, and no streamed record passes; most of the decodes carry
 *      bit errors (the cases test what they are meant to).
 *   2. At the SNR it starts to decode at (600S at -0.5 and 0 dB, 1200S at 2.5 and 3 dB, 2400S at
 *      7 and 7.5 dB; seeds 1 to 8): no decode with a bit error is a success, whole or streamed.
 *      Of those decodes, at least three clear both noise thresholds (the bit doubt alone refuses
 *      them), and at the higher SNR of 600S and 1200S most exact decodes are a success on both
 *      paths (the gate does not buy the first by refusing the step).
 *   3. Over it, where the study's nominal white-noise points read (600S at 0.5 dB, 1200S at
 *      3.5 dB, 2400S at 8.5 dB; seeds 1 to 8): the bytes are the payload with the EOM found, and
 *      at least 7 of the 8 are a success whole and 7 streamed with every record passing (1200S
 *      seed 6 is exact with a second path of 4 other bits at a third of its probability, 1.4
 *      bits in doubt, and is refused). Noise thresholds 0.5 dB higher fail this on the stream.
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
    struct Rec { size_t at, n; bool passes; };
    std::vector<Rec> recs;   // the streamed records' bytes: offset, count, verdict

    /// A streamed record that passed the gate carries a byte that is not data's
    bool wrong_record_passes(const std::vector<uint8_t>& data) const {
        for (const auto& k : recs) {
            if (!k.passes) continue;
            for (size_t i = k.at; i < k.at + k.n; i++)
                if (i >= data.size() || streamed[i] != data[i]) return true;
        }
        return false;
    }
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
            r.recs.push_back({r.streamed.size(), b.data.size(), b.passes});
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
    printf("%-5s %+.1f dB seed %u: %s ... FAIL\n", tag, snr, seed, what);
    failed++;
}

struct Case {
    Mode mode;
    const char* tag;
    size_t bytes;        // payload: 4 s of data
    double under[2];     // SNRs in 3 kHz under the one the mode decodes at (the second may repeat the first)
    double edge[2];      // SNRs it starts to decode at: error events of a few bits among exact decodes
    bool edge_passes;    // most exact decodes at edge[1] are a success
    double over;         // where the study's nominal white-noise point reads
};

/// Every streamed record with bytes passed the gate, and the stream's own verdict is a success
static bool stream_ok(const Read& r) { return r.fin.success && r.all_pass; }

int main() {
    const Case cases[] = {{Mode::M600_SHORT, "600S", 300, {-2.0, -1.5}, {-0.5, 0.0}, true, 0.5},
                          {Mode::M1200_SHORT, "1200S", 600, {0.0, 1.0}, {2.5, 3.0}, true, 3.5},
                          {Mode::M2400_SHORT, "2400S", 1200, {5.0, 5.0}, {7.0, 7.5}, false, 8.5}};
    int doubted = 0;   // decodes with bit errors that clear both noise thresholds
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
                printf("%-5s %+.1f dB seed %u: whole %ld bit errors, success=%d, quality %.1f dB (threshold %.1f); "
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
        for (int k = 0; k < 2; k++) {
            const double snr = c.edge[k];
            int exact_n = 0, exact_ok = 0;
            for (unsigned seed = 1; seed <= 8; seed++) {
                const auto data = payload(c.bytes, 40 + seed);
                auto enc = ModemTX(tcfg).encode(data);
                if (!enc.ok()) { check(false, c.tag, snr, seed, "encode"); continue; }
                const Read r = read(noisy(enc.value(), snr, 100 * seed + 7));
                const long we = bit_errors(r.whole.data, data), se = bit_errors(r.streamed, data);
                printf("%-5s %+.1f dB seed %u: whole %ld bit errors, success=%d, quality %.2f dB, worst block %.2f dB, "
                       "%.3f bits in doubt; streamed %ld bit errors, success=%d, every record passes=%d, quality %.2f dB, "
                       "worst block %.2f dB, %.3f bits in doubt\n", c.tag, snr, seed, we, r.whole.success,
                       r.whole.quality_db, r.whole.block_quality_min_db, r.whole.bit_doubt_max, se, r.fin.success,
                       r.all_pass, r.fin.quality_db, r.fin.block_quality_min_db, r.fin.bit_doubt_max);
                check(we == 0 || !r.whole.success, c.tag, snr, seed, "whole: bit errors, so no success");
                check(se == 0 || !stream_ok(r), c.tag, snr, seed, "streamed: bit errors, so no success with every record passing");
                check(!r.wrong_record_passes(data), c.tag, snr, seed, "streamed: no record with a wrong byte passes the gate");
                auto clears = [](const DecodeResult& d) {
                    return d.quality_db >= d.quality_threshold_db && d.block_quality_min_db >= d.block_quality_threshold_db;
                };
                if (we > 0 && clears(r.whole)) {
                    doubted++;
                    check(r.whole.bit_doubt_max > r.whole.bit_doubt_threshold, c.tag, snr, seed,
                          "whole: bit errors over both noise thresholds are over the bit doubt threshold");
                }
                if (se > 0 && clears(r.fin)) {
                    doubted++;
                    check(r.fin.bit_doubt_max > r.fin.bit_doubt_threshold, c.tag, snr, seed,
                          "streamed: bit errors over both noise thresholds are over the bit doubt threshold");
                }
                if (k == 1) {
                    exact_n += (we == 0) + (se == 0);
                    exact_ok += (we == 0 && r.whole.success) + (se == 0 && stream_ok(r));
                }
            }
            if (k == 1 && c.edge_passes) {
                printf("%-5s %+.1f dB: %d of %d exact decodes are a success\n", c.tag, snr, exact_ok, exact_n);
                check(exact_n >= 8 && 2 * exact_ok > exact_n, c.tag, snr, 0, "most exact decodes where the mode starts to decode are a success");
            }
        }
        int whole_ok = 0, stream_n = 0;
        for (unsigned seed = 1; seed <= 8; seed++) {
            const auto data = payload(c.bytes, 40 + seed);
            auto enc = ModemTX(tcfg).encode(data);
            if (!enc.ok()) { check(false, c.tag, c.over, seed, "encode"); continue; }
            const Read r = read(noisy(enc.value(), c.over, 100 * seed + 7));
            printf("%-5s %+.1f dB seed %u: whole success=%d, quality %.2f dB (threshold %.2f), worst block %.2f dB "
                   "(threshold %.2f), %.3f bits in doubt; streamed success=%d, every record passes=%d, quality %.2f dB, "
                   "worst block %.2f dB, %.3f bits in doubt\n", c.tag, c.over, seed, r.whole.success, r.whole.quality_db,
                   r.whole.quality_threshold_db, r.whole.block_quality_min_db, r.whole.block_quality_threshold_db,
                   r.whole.bit_doubt_max, r.fin.success, r.all_pass, r.fin.quality_db, r.fin.block_quality_min_db,
                   r.fin.bit_doubt_max);
            check(r.whole.data == data && r.streamed == data, c.tag, c.over, seed, "the bytes are the payload, whole and streamed");
            check(r.whole.eom_sequence && r.fin.eom_sequence && r.eom, c.tag, c.over, seed, "EOM found, whole and streamed");
            whole_ok += r.whole.success;
            stream_n += stream_ok(r);
        }
        printf("%-5s %+.1f dB: %d of 8 a success whole, %d streamed\n", c.tag, c.over, whole_ok, stream_n);
        check(whole_ok >= 7, c.tag, c.over, 0, "whole: at least 7 of 8 a success");
        check(stream_n >= 7, c.tag, c.over, 0, "streamed: at least 7 of 8 a success with every record passing");
    }
    printf("%d decodes with bit errors cleared both noise thresholds\n", doubted);
    check(doubted >= 3, "all", 0.0, 0, "at least three decodes with bit errors clear both noise thresholds");
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}

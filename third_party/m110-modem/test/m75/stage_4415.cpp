// m75_stage_4415 - which 75L receiver stage loses a capture that m75_ber --save wrote.
//
// SPDX-License-Identifier: GPL-3.0-only
//
// Usage: m75_stage_4415 CAPTURE.f32   (with CAPTURE.f32.wanted and .other beside it)
//
// Runs the receiver's own acquisition and then each data decode m75::receive_data can run
// (first profile, second profile, coherent retry at each fixed timing) on its own, and prints
// for each: the channel disagreement p that receive_data chooses by, the EOM, whether the gate
// passes, and the bit errors against the wanted payload, per 360-bit block. other_match: the
// best agreement of the decoded bits with the interferer's payload over all bit offsets (0.5:
// unrelated). It changes nothing in the receiver.

#include "api/modem.h"
#include "m110a/m75_rx.h"

#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

using namespace m110a;
using namespace m110a::m75;

namespace {

std::vector<char> slurp(const std::string& path) {
    std::ifstream f(path, std::ios::binary);
    if (!f) { fprintf(stderr, "cannot read %s\n", path.c_str()); exit(2); }
    return std::vector<char>(std::istreambuf_iterator<char>(f), {});
}

std::vector<int> bits_of(const std::vector<uint8_t>& d) {
    std::vector<int> b;
    for (uint8_t c : d)
        for (int k = 0; k < 8; k++) b.push_back((c >> k) & 1);
    return b;
}

void show(const char* name, const RxOut& r, const std::vector<int>& wanted, const std::vector<int>& other,
          const RxTuning& t) {
    const std::vector<int> got = bits_of(r.data);
    long err = 0;
    std::string blocks;
    for (size_t b = 0; b < wanted.size(); b += 360) {
        long e = 0;
        for (size_t i = b; i < wanted.size() && i < b + 360; i++) e += i >= got.size() || got[i] != wanted[i];
        err += e;
        blocks += (b ? "," : "") + std::to_string(e);
    }
    double match = 0;
    const size_t n = std::min<size_t>(got.size(), 1440);
    for (size_t off = 0; n && off + n <= other.size(); off++) {
        size_t same = 0;
        for (size_t i = 0; i < n; i++) same += got[i] == other[off + i];
        match = std::max(match, double(same) / n);
    }
    printf("%-18s p=%.4f eom_bit=%ld gate=%d unreliable=%.3g bytes=%zu err=%ld by_block=%s other_match=%.3f\n", name,
           r.p, r.eom_bit, gate_passes(r, ModeId::M75NL, t) ? 1 : 0, r.unreliable, r.data.size(), err,
           blocks.c_str(), match);
}

}  // namespace

int main(int argc, char** argv) {
    if (argc != 2) { fprintf(stderr, "usage: m75_stage_4415 CAPTURE.f32\n"); return 2; }
    const std::string path = argv[1];
    const auto raw = slurp(path);
    std::vector<float> rf(raw.size() / sizeof(float));
    std::memcpy(rf.data(), raw.data(), rf.size() * sizeof(float));
    const auto w = slurp(path + ".wanted"), o = slurp(path + ".other");
    const std::vector<int> wanted = bits_of({w.begin(), w.end()}), other = bits_of({o.begin(), o.end()});

    const api::RxConfig cfg;
    const float fs = 48000, carrier = cfg.carrier_freq;
    const RxTuning t = default_tuning();
    ExciseStats ex;
    const std::vector<float>& in = excised(rf, fs, carrier, &ex);
    const Acquisition a = acquire_cached(in, fs, carrier, cfg.coarse_search_range);
    printf("acquisition found=%d z=%.1f data_start=%ld foff=%+.2f D1,D2=%d,%d excised_frames=%ld\n", a.found ? 1 : 0,
           a.z, static_cast<long>(a.data_start), a.freq_offset_hz, a.d1, a.d2, static_cast<long>(ex.hit_frames));
    if (!a.found) return 0;

    const int sps = 20;
    std::vector<std::complex<float>> y;
    matched_filter(in, fs, carrier + a.freq_offset_hz, sps,
                   a.data_start - static_cast<long>(brain::P_FRAME_LENGTH + 64) * sps, y, in.size(), true);
    const auto pre = BrainPreambleEncoder().encode(1, true);
    const std::vector<std::complex<float>> last(pre.end() - brain::P_FRAME_LENGTH, pre.end());
    auto one = [&](const char* name, const RxTuning& tuning, long offset) {
        Profile profile(y, sps, a.data_start + offset, ModeId::M75NL, last, tuning);
        profile.advance();
        RxOut r;
        r.acq = a;
        r.preamble = true;
        profile.finish(r);
        show(name, r, wanted, other, t);
    };
    one("first", t, 0);
    RxTuning t2 = t;
    t2.profile_alpha = t.alt_profile_alpha;
    t2.max_drift_ppm = t.alt_max_drift_ppm;
    t2.centre_alpha = t.alt_centre_alpha;
    t2.window_ms = t.alt_window_ms;
    t2.per_tap_noise = t.alt_per_tap_noise;
    one("second", t2, 0);
    RxTuning fixed = t;
    fixed.window_ms = 0;
    for (long off = -sps / 2; off <= sps / 2; off += sps / 4)
        one(("coherent" + std::to_string(off)).c_str(), fixed, off);
    return 0;
}

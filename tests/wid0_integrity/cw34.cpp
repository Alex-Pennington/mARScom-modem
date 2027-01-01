// SPDX-License-Identifier: GPL-3.0-or-later
// Stock-only offline shape and count evidence. No admission or delivery changes.
#include "m110d/appd_tx.h"
#include <cassert>
#include <cstdio>
#include <random>
#include <sys/resource.h>
#include <time.h>

using namespace m110d;
using Samples = std::vector<double>;

static long long ns() {
    timespec t{};
    if (clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t)) std::abort();
    return t.tv_sec*1000000000LL + t.tv_nsec;
}

static Samples render(const std::vector<cplx>& chips) {
    auto v = tx_modulate(chips, 9600, 0.9);
    v.insert(v.begin(), 1920, 0.);
    v.resize(v.size()+1920);
    return v;
}

static void probe(int seed, int wid, const char* kind, const Samples& v,
                  const std::vector<uint8_t>& truth) {
    AppDRx rx(RxOptions{});
    const auto start = ns();
    const auto x = rx.run(v, 9600);
    const auto elapsed = ns()-start;
    rusage u{};
    if (getrusage(RUSAGE_SELF, &u)) std::abort();
    const auto& w = x.wid;
    const bool suspect = w.checksum_ok && x.preamble_shape == "single-fixed" &&
        x.wid_votes == 1 && x.count_parity_ok && x.data_start_sample >= double(v.size());
    const bool exact = x.eom && x.eom_bit == 8*long(truth.size()) &&
        x.bytes.size() == truth.size() && !std::memcmp(x.bytes.data(), truth.data(), truth.size());
    std::printf("%d %d %s %zu %s %d %d %d %d %d %d %d %.10f %d %d %d %zu %d %d %lld %ld\n",
                seed, wid, kind, v.size(), x.preamble_shape.empty() ? "-" : x.preamble_shape.c_str(),
                int(w.checksum_ok), w.raw, w.waveform, x.wid_votes, int(x.count_parity_ok),
                int(x.counts.size()), x.counts.empty() ? -1 : x.counts.front(), x.data_start_sample,
                int(suspect), int(x.payload_attempted), x.blocks_decoded, x.bytes.size(), int(x.eom),
                int(exact), elapsed, u.ru_maxrss);
    std::fflush(stdout);
}

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const int seed = std::stoi(argv[1]), wid = std::stoi(argv[2]);
    if ((seed != 26133304 && seed != 26133404) || (wid != 0 && wid != 1)) return 2;
    std::mt19937 gen(seed);
    std::vector<uint8_t> msg(15);
    for (auto& p : msg) p = gen() & 255;
    std::string err;
    TxConfig c;
    c.wid = wid;
    c.tlc_blocks = 0;
    c.single_fixed = true;
    c.superframes = 1;
    if (!tx_check(c, err)) return 3;
    auto single = tx_symbols(c, msg);
    if (single.size() < 320) return 4;
    c.superframes = 32;
    if (tx_check(c, err)) return 5;
    c.single_fixed = false;
    c.superframes = 3;
    if (!tx_check(c, err)) return 6;
    auto nine = render(tx_symbols(c, msg));

    // Negative fixture only. Change exactly the count field, never the payload.
    int decoded = -1, dibits[kCountSyms];
    const int cb = count_byte(31);
    if (!count_from_bits(cb, decoded) || decoded != 31) return 7;
    for (int j = 0; j < kCountSyms; ++j) dibits[j] = (cb >> (2*(kCountSyms-1-j))) & 3;
    auto bad = single;
    std::vector<cplx> count;
    tx_walsh_section(count, kCountPN, dibits, kCountSyms, true);
    std::copy(count.begin(), count.end(), bad.begin()+kWalshLen);
    if (bad == single) return 8;
    auto good = render(single), challenge = render(bad);
    if (good.size() != challenge.size() || nine.size() <= 4444) return 9;
    // Match clean single and challenge amplitudes outside the altered SRRC support.
    size_t peak = 3600;
    for (size_t i = 3600; i < good.size(); ++i)
        if (std::abs(good[i]) > std::abs(good[peak])) peak = i;
    const double scale = good[peak]/challenge[peak];
    if (!std::isfinite(scale) || scale <= 0) return 10;
    double power = 0;
    for (size_t i = 0; i < good.size(); ++i) {
        challenge[i] *= scale;
        if ((i < 2048 || i >= 2656) && std::abs(challenge[i]-good[i]) > 1e-12) return 11;
        power += good[i]*good[i];
    }
    if (seed == 26133404) {
        std::normal_distribution<double> noise(0, std::sqrt(power/good.size()*std::pow(10., -.8)));
        for (size_t i = 0; i < nine.size(); ++i) {
            const double z = noise(gen);
            nine[i] += z;
            if (i < good.size()) {
                good[i] += z;
                challenge[i] += z;
            }
        }
    }
    probe(seed, wid, "single", good, msg);
    probe(seed, wid, "negative", challenge, msg);
    probe(seed, wid, "nine", nine, msg);
    nine.resize(4444);
    probe(seed, wid, "cut", nine, msg);
}

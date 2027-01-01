// SPDX-License-Identifier: GPL-3.0-or-later
// Offline paired file read. One immutable waveform shared by both arms.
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

template<class T> static void hex(const T& data) {
    if (data.empty()) std::printf("-");
    for (auto b : data) std::printf("%02x", unsigned(b) & 255u);
}

static void probe(int arm, const Samples& v) {
    cw35_log.clear();
    RxOptions opts;
    opts.require_single_zero = arm;
    AppDRx rx(opts);
    const auto start = ns();
    const auto x = rx.run(v, 9600);
    const auto elapsed = ns()-start;
    rusage u{};
    if (getrusage(RUSAGE_SELF, &u)) std::abort();
    const auto& w = x.wid;
    std::printf("%d %s %d %d %d %d %d %d %.10f %d %d %d %ld %lld %ld ",
                arm, x.preamble_shape.empty() ? "-" : x.preamble_shape.c_str(),
                int(w.checksum_ok), w.raw, w.waveform, x.wid_votes, int(x.count_parity_ok),
                x.counts.empty() ? -1 : x.counts.front(), x.data_start_sample,
                int(x.payload_attempted), x.blocks_decoded, int(x.eom), x.eom_bit,
                elapsed, u.ru_maxrss);
    hex(x.bytes);
    for (const auto& a : cw35_log) {
        std::printf(" %d/%d/%d/%d/%d/%d", a.fixed, a.route, a.raw, a.ok, a.veto, a.parity);
        for (int c : a.fields) std::printf("/%d", c);
    }
    std::puts("");
}

static Samples negative(const std::vector<cplx>& single, const Samples& good, int n) {
    // Negative fixture only. Change exactly the count field, never the payload.
    int decoded = -1, dibits[kCountSyms];
    const int cb = count_byte(n);
    if (!count_from_bits(cb, decoded) || decoded != n) std::abort();
    for (int j = 0; j < kCountSyms; ++j) dibits[j] = (cb >> (2*(kCountSyms-1-j))) & 3;
    auto bad = single;
    std::vector<cplx> count;
    tx_walsh_section(count, kCountPN, dibits, kCountSyms, true);
    std::copy(count.begin(), count.end(), bad.begin()+kWalshLen);
    if (bad == single) std::abort();
    auto challenge = render(bad);
    if (good.size() != challenge.size()) std::abort();
    // Match clean single and challenge amplitudes outside the altered SRRC support.
    size_t peak = 3600;
    for (size_t i = 3600; i < good.size(); ++i)
        if (std::abs(good[i]) > std::abs(good[peak])) peak = i;
    const double scale = good[peak]/challenge[peak];
    if (!std::isfinite(scale) || scale <= 0) std::abort();
    for (size_t i = 0; i < good.size(); ++i) {
        challenge[i] *= scale;
        if ((i < 2048 || i >= 2656) && std::abs(challenge[i]-good[i]) > 1e-12) std::abort();
    }
    return challenge;
}

int main(int argc, char** argv) {
    if (argc != 6) return 2;
    const int seed = std::stoi(argv[1]), wid = std::stoi(argv[2]);
    if ((seed < 26133504 || seed > 26133804 || seed % 100 != 4) || (wid != 0 && wid != 1)) return 2;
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

    const int which = std::stoi(argv[3]), first = std::stoi(argv[4]);
    if (which < 0 || which > 6 || (first != 0 && first != 1)) return 7;
    const auto good = render(single);
    if (nine.size() <= 4444) return 8;
    double power = 0;
    for (double x : good) power += x*x;
    power /= good.size();
    auto v = which == 1 || which == 2 ? nine :
             which == 3 ? negative(single, good, 31) :
             which == 4 ? negative(single, good, 1) : good;
    if (which == 2) v.resize(4444);
    std::normal_distribution<double> noise(0, std::sqrt(power*std::pow(10., -.8)));
    if (which >= 5) {
        v.resize(31232);
        std::mt19937 noise_gen(seed ^ (wid ? 0x329fa4u : 0x9e3c23u));
        for (double& x : v) x = noise(noise_gen);
        if (which == 6) {
            const double amp = std::sqrt(2*power*std::pow(10., .3));
            for (int i = 0; i < 10240; ++i) {
                const double t = 19072.+i, f = 1638.+120.*t/31231.;
                const double edge = std::min({1., i/96., (10239-i)/96.});
                v[19072+i] += edge*amp*std::cos(2.92+2*M_PI*f*t/9600.);
            }
        }
    } else if ((seed/100)%2 == 0) {
        for (double& x : v) x += noise(gen);
    }
    FILE* file = std::fopen(argv[5], "wb");
    if (!file || std::fwrite(v.data(), sizeof(double), v.size(), file) != v.size()
        || std::fclose(file)) return 9;
    std::printf("%d %d %d %zu ", seed, wid, which, v.size());
    hex(msg);
    std::puts("");
    probe(first, v);
    probe(1-first, v);
}

// SPDX-License-Identifier: GPL-3.0-or-later
// Two independently generated, valid messages. The observer cannot see their truth.
#include "appc_rx.h"
#include "appc_tx.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <random>
#include <sys/resource.h>

namespace {
using namespace appc;
using Bytes = std::vector<uint8_t>;

Bytes payload(std::mt19937& rng, size_t size) {
    Bytes bytes(size);
    for (auto& byte : bytes) byte = uint8_t(rng());
    auto bits = bytes_to_bits(bytes, false);
    for (int i = 31; i >= 0; --i) bits.push_back((kEom >> i) & 1);
    uint32_t marker = 0;
    for (size_t i = 0; i < bits.size(); ++i) {
        marker = (marker << 1) | bits[i];
        if (i >= 31 && marker == kEom && i+1 != bits.size()) std::abort();
    }
    return bytes;
}

bool matches(const Burst& report, const TxConfig& tx, const Bytes& expected) {
    return report.eom_seen && report.mode.rate == tx.mode.rate &&
           report.mode.intlv == tx.mode.intlv && report.bytes == expected &&
           report.bits == bytes_to_bits(expected, false);
}
}

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    const int seed = std::stoi(argv[1]);
    if (seed < 26124500 || seed >= 26124510) return 2;
    std::mt19937 rng(seed);
    TxConfig first, second;
    first.mode = second.mode = {Rate::R3200, Intlv::S};
    first.tail_silence_s = second.lead_silence_s = 0;
    const Bytes a = payload(rng, 428+(seed-26124500)/2);
    const Bytes b = payload(rng, 64);
    auto signal = tx_baseband(first, a);
    const auto later = tx_baseband(second, b);
    const size_t join = signal.size();
    signal.insert(signal.end(), later.begin(), later.end());
    const auto audio = upconvert(signal, first.level);
    RxConfig cfg;
    cfg.max_bursts = 2;
    cfg.busy_recovery = RxConfig::BusyRecovery::off;
    auto t = std::clock();
    const auto reports = decode_audio(audio, kTxRate, cfg);
    double cpu = double(std::clock()-t)/CLOCKS_PER_SEC;
    rusage u{};
    getrusage(RUSAGE_SELF, &u);
    std::printf("run %d %zu %zu %zu %.6f %ld\n", seed, a.size(), join, reports.size(), cpu, u.ru_maxrss);
    for (const auto& x : reports)
        std::printf("burst %ld %zu %d %d %d %d\n", x.start_sample, x.bits.size(),
                    int(x.clean), int(x.eom_seen), int(matches(x, first, a)), int(matches(x, second, b)));
}

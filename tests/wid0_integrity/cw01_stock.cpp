// SPDX-License-Identifier: GPL-3.0-or-later
// Compiled after the public WID 0 transmit fixture by cw01_stock.py.
#include "cw01.h"
#include <sys/resource.h>
#include <time.h>

long long thread_ns() {
    timespec t{};
    if (clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t)) std::abort();
    return t.tv_sec*1000000000LL+t.tv_nsec;
}

int main(int argc, char** argv) {
    if (argc != 5 && argc != 6) return 2;
    const bool extend = argc == 6;
    const int seed = std::stoi(argv[1]);
    const std::string mode = argv[2], order = argv[3];
    if (order != "01" && order != "10" && order != "-") return 2;
    appe::Rng rng(seed, 13);
    std::string truth;
    while (int(truth.size()) < 15-(seed&1)) truth += char(32+int(rng.uniform()*95));
    appe::Config cfg;
    cfg.seed = seed;
    cfg.snr_db = 8;
    cfg.foff_hz = 75;
    cfg.ppm = 20;
    cfg.paths = {{0,0,0.5,0},{2,0,0.5,0}};
    cfg.bp_lo_hz = 300;
    cfg.bp_hi_hz = 2700;
    appe::Stats stats;
    auto tx = burst(truth, 0);
    auto audio = mode == "clean" ? tx : appe::apply(tx, kSampleRate, cfg, stats);
    const auto prefix = audio.size();
    if (extend) {
        if (std::string(argv[5]) != "long-noise" || (mode != "null" && mode != "nullcw")) return 2;
        audio.resize(prefix + 12*kSampleRate);
    }
    if (mode == "null" || mode == "nullcw") {
        appe::Rng noise(seed, 1);
        for (auto& x : audio) x = std::sqrt(stats.noise_var)*noise.normal();
        appe::run_biquads(appe::audio_filter(cfg, kSampleRate), audio);
    }
    if (mode == "cw" || mode == "sweep" || mode == "nullcw") {
        const int i = seed%100;
        const double hz = 501.37+283.71*(i%8);
        const double span = mode == "sweep" ? (i%2 ? -160. : 160.) : 0.;
        const double amp = std::sqrt(2*stats.span.power);
        for (size_t t = 0; t < audio.size(); ++t) {
            double f = hz+span*0.5*t/(audio.size()-1);
            audio[t] += amp*std::cos(.73*i+cw01::tau*f*t/kSampleRate);
        }
    }
    FILE* wave = std::fopen(argv[4], "wb");
    if (!wave || std::fwrite(audio.data(), sizeof(double), audio.size(), wave) != audio.size()
              || std::fclose(wave)) return 3;
    if (order == "-") return 0;
    for (unsigned char x : truth) std::printf("%02x", x);
    std::puts("");
    for (char arm : order) {
        auto input = audio;
        const auto before = thread_ns();
        const int fit = arm == '1' ? cw01::subtract(audio, input) : 0;
        auto r = AppDRx(RxOptions{}).run(input, kSampleRate);
        const auto elapsed = thread_ns()-before;
        if (!fit && input != audio) return 4;
        // Additional diagnostic fields only. All decisions above are native.
        std::fprintf(stderr, "%c %d %d %d %d %d %d %d %s %s\n", arm, r.wid.raw,
                     r.wid.constraint, r.wid_votes, int(r.count_parity_ok),
                     int(r.data_start_sample >= 0), r.superframes_seen, int(r.eq_used),
                     r.preamble_shape.empty() ? "-" : r.preamble_shape.c_str(),
                     r.payload_skip_reason.empty() ? "-" : r.payload_skip_reason.c_str());
        if (extend)
            std::fprintf(stderr, "extent %c %zu %zu %.9f %.9f %.9f\n", arm, prefix,
                         audio.size(), r.acq_time, r.preamble_start_sample, r.data_start_sample);
        rusage u{};
        if (getrusage(RUSAGE_SELF, &u)) return 5;
        std::printf("%c %d %d %d %d %d %d %d %ld %d %lld %ld ", arm, fit,
                    int(r.acquired), int(r.wid.checksum_ok), int(r.wid.waveform),
                    int(r.wid.interleaver), int(r.payload_attempted), int(r.eom),
                    long(r.eom_bit), int(r.blocks_decoded), elapsed, u.ru_maxrss);
        for (unsigned char x : r.bytes) std::printf("%02x", x);
        std::puts("");
    }
}

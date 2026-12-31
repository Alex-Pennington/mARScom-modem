// SPDX-License-Identifier: GPL-3.0-or-later
// Continues the pinned cw01_stock.cpp immediately after the ordinary channel.
    if (argc != 5 || order != "01" || seed < 26125600 || seed > 26125607) return 2;
    constexpr int cut = kSampleRate/5 + kPreambleFrames *
        (9+kCountSyms+kWidSyms)*kWalshLen*(kSampleRate/2400);
    static_assert(cut == 8832);
    if (audio.size() <= cut+48) return 3;
    if (mode == "full" || mode == "early" || mode == "late") {
        const int i = seed-26125600;
        const double hz = 650.+247.*i;
        const double span = i%2 ? -240. : 240.;
        const double amp = std::sqrt(2*stats.span.power*std::pow(10., .2));
        for (size_t n = 0; n < audio.size(); ++n) {
            const double t = double(n);
            const double w = std::clamp((t-cut+48.)/96., 0., 1.);
            const double scale = mode == "late" ? w : mode == "early" ? 1.-w : 1.;
            const double f = hz + .5*span*t/(audio.size()-1);
            audio[n] += scale*amp*std::cos(.73*i+cw01::tau*f*t/kSampleRate);
        }
    } else if (mode != "dual" && mode != "clean") return 2;
    FILE* wave = std::fopen(argv[4], "wb");
    if (!wave || std::fwrite(audio.data(), sizeof(double), audio.size(), wave) != audio.size()
              || std::fclose(wave)) return 4;
    const auto before = thread_ns();
    auto r = AppDRx(RxOptions{}).run(audio, kSampleRate);
    const auto elapsed = thread_ns()-before;
    rusage usage{};
    if (getrusage(RUSAGE_SELF, &usage)) return 5;
    for (unsigned char x : truth) std::printf("%02x", x);
    std::printf("\n0 0 %d %d %d %d %d %d %ld %d %lld %ld ", int(r.acquired),
                int(r.wid.checksum_ok), int(r.wid.waveform), int(r.wid.interleaver),
                int(r.payload_attempted), int(r.eom), long(r.eom_bit),
                r.blocks_decoded, elapsed, usage.ru_maxrss);
    for (unsigned char x : r.bytes) std::printf("%02x", x);
    std::printf("\n%d %d %d %.6f %.6f\n", r.wid.constraint, r.wid_votes,
                int(r.count_parity_ok), r.preamble_start_sample, r.data_start_sample);
}

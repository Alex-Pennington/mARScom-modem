// SPDX-License-Identifier: GPL-3.0-or-later
// Both decoders see the same rendered input. The scorer alone uses truth.
    if (mode == "null" || mode == "nullcw") {
        appe::Rng noise(seed, 1);
        for (auto& x : audio) x = std::sqrt(stats.noise_var)*noise.normal();
        appe::run_biquads(appe::audio_filter(cfg, kSampleRate), audio);
    }
    if (mode == "full" || mode == "early" || mode == "late" || mode == "nullcw") {
        const int i = seed % 100;
        const double hz = 650.+247.*i, span = i%2 ? -240. : 240.;
        const double amp = std::sqrt(2*stats.span.power*std::pow(10., .2));
        for (size_t n = 0; n < audio.size(); ++n) {
            const double t = double(n);
            const double w = std::clamp((t-8832.+48.)/96., 0., 1.);
            const double scale = mode == "early" ? 1.-w : mode == "late" ? w : 1.;
            const double f = hz + .5*span*t/(audio.size()-1);
            audio[n] += scale*amp*std::cos(.73*i+cw01::tau*f*t/kSampleRate);
        }
    }
    if (mode == "cut") audio.resize(8832+3*5120);
    FILE* f = std::fopen(argv[4], "wb");
    if (!f || std::fwrite(audio.data(), sizeof(double), audio.size(), f) != audio.size()
           || std::fclose(f)) return 4;
    for (unsigned char x : truth) std::printf("%02x", x);
    std::printf(" %zu\n", audio.size());
    for (char arm : order) {
        AppDRx rx(RxOptions{});
        rx.id05_enable = arm == '1';
        const auto before = thread_ns();
        auto x = rx.run(audio, kSampleRate);
        const auto elapsed = thread_ns()-before;
        rusage u{};
        if (getrusage(RUSAGE_SELF, &u)) return 5;
        std::printf("%c %lld %ld %d %d %d %zu ", arm, elapsed, u.ru_maxrss,
                    int(rx.id05_tried), int(rx.id05_pass), rx.id05_raw, rx.id05_frames.size());
        for (const auto& v : rx.id05_frames) std::printf("%ld %d %d ", v.m, v.count, v.raw);
        print(0, 0, x);
    }
}

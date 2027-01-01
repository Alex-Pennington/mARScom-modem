// SPDX-License-Identifier: GPL-3.0-or-later
// One waveform per process, both arms use the same vectors.
    const bool probed = mode == "three";
    if (probed) audio.insert(audio.begin(), 1920, 0.);
    if (mode == "null") {
        appe::Rng noise(seed, 1);
        for (auto& x : audio) x = std::sqrt(stats.noise_var)*noise.normal();
        appe::run_biquads(appe::audio_filter(cfg, kSampleRate), audio);
    }
    FILE* f = std::fopen(argv[4], "wb");
    if (!f || std::fwrite(audio.data(), sizeof(double), audio.size(), f) != audio.size()
           || std::fclose(f)) return 4;
    for (unsigned char x : truth) std::printf("%02x", x);
    std::printf(" %zu\n", audio.size());

    auto reset = []() { id03_last = -1; id03_wait = id03_track = 0; };
    auto report = [&](const char* name, char arm, size_t size, long long cpu,
                      const RxResult& x, int early, int emitted, int waits, int tracks) {
        rusage u{};
        if (getrusage(RUSAGE_SELF, &u)) std::abort();
        std::printf("%s %c %zu %lld %ld %d %d %d %d %d %d %.17g %d %d ",
                    name, arm, size, cpu, u.ru_maxrss, early, emitted, waits, tracks,
                    id03_wait, id03_track, id03_last, int(x.end_by_input),
                    int(x.payload_skip_reason == "first probe incomplete"));
        print(0, 0, x);
    };
    const size_t mid = 10752 + 64;
    for (const auto& cut : std::vector<std::pair<const char*, size_t>>{
            {"full", audio.size()}, {"edge", 10752}, {"half", mid},
            {"last", 10752+124}, {"past", 10752+144}}) {
        if (!probed && std::strcmp(cut.first, "full") != 0) continue;
        if (cut.second > audio.size()) return 6;
        const std::vector<double> input(audio.begin(), audio.begin()+cut.second);
        for (char arm : order) {
            RxOptions opt;
            opt.id03_guard = arm == '1';
            reset();
            const auto begin = thread_ns();
            const auto result = AppDRx(opt).run(input, kSampleRate);
            report(cut.first, arm, input.size(), thread_ns()-begin, result, 0, 0, 0, 0);
        }
    }
    if (!probed) return 0;
    const std::vector<double> head(audio.begin(), audio.begin()+mid);
    const std::vector<double> tail(audio.begin()+mid, audio.end());
    for (char arm : order) {
        RxOptions opt;
        opt.id03_guard = arm == '1';
        reset();
        int count = 0;
        RxResult r;
        const auto begin = thread_ns();
        StreamRx stream(opt, kSampleRate, 120., [&](const RxResult& x, long long, int fs,
                                                    const std::string& note) {
            if (fs != kSampleRate || !note.empty()) std::abort();
            r = x;
            ++count;
        });
        stream.push(head);
        const int early = count, waits = id03_wait, tracks = id03_track;
        stream.push(tail);
        stream.finish();
        report("stream", arm, audio.size(), thread_ns()-begin, r, early, count, waits, tracks);
    }
}

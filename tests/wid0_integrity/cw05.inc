// SPDX-License-Identifier: GPL-3.0-or-later
// Appended after the CW01 channel in an offline test executable.
    const bool saved = seed == 26125601 || seed == 26125603;
    if (argc != 5 || order != "01") return 2;
    if (saved) {
        if (mode != "early" && !(seed == 26125601 && mode == "full")) return 2;
        FILE* f = std::fopen(argv[4], "rb");
        if (!f || std::fread(audio.data(), sizeof(double), audio.size(), f) != audio.size()
               || std::fgetc(f) != EOF || std::ferror(f) || std::fclose(f)) return 3;
    } else {
        if (seed < 26125700 || seed > 26125707) return 2;
        if (mode == "null" || mode == "nullcw") {
            appe::Rng noise(seed, 1);
            for (auto& x : audio) x = std::sqrt(stats.noise_var)*noise.normal();
            appe::run_biquads(appe::audio_filter(cfg, kSampleRate), audio);
        }
        if (mode == "full" || mode == "early" || mode == "nullcw" || mode == "othercw") {
            const int i = seed-26125700;
            const double hz = 650.+247.*i;
            const double span = i%2 ? -240. : 240.;
            const double amp = std::sqrt(2*stats.span.power*std::pow(10., .2));
            for (size_t n = 0; n < audio.size(); ++n) {
                const double t = double(n);
                const double w = std::clamp((t-8832.+48.)/96., 0., 1.);
                const double scale = mode == "early" ? 1.-w : 1.;
                const double f = hz + .5*span*t/(audio.size()-1);
                audio[n] += scale*amp*std::cos(.73*i+cw01::tau*f*t/kSampleRate);
            }
        } else if (mode != "dual" && mode != "clean" && mode != "other" && mode != "null") return 2;
        FILE* f = std::fopen(argv[4], "wb");
        if (!f || std::fwrite(audio.data(), sizeof(double), audio.size(), f) != audio.size()
               || std::fclose(f)) return 4;
    }
    // No exposure, payload, true start or seed enters the trial.
    struct Attempt { int shift; unsigned mask; RxResult rx; };
    std::vector<Attempt> alt;
    auto retry = [](const std::vector<double>& y, const RxResult& r, std::vector<Attempt>& log) {
        if (!r.acquired || r.wid.checksum_ok || r.payload_attempted || r.eom ||
            !r.bytes.empty() || r.blocks_decoded || r.wid.waveform > 0) return -1;
        constexpr long frame = (9+kCountSyms+kWidSyms)*kWalshLen*(kSampleRate/2400);
        static_assert(frame == 2304 && kSampleRate == 9600);
        const long anchor = std::lround(r.acq_time*kSampleRate);
        int choice = -1;
        bool conflict = false;
        for (int shift : {-2, -1, 1, 2}) {
            long center = anchor + shift*frame;
            RxOptions opts;
            // The native local refinement can move one more sample.
            opts.acq_lo = std::max(0L, center-63);
            opts.acq_hi = std::min(long(y.size())-1, center+63);
            if (opts.acq_hi < opts.acq_lo) continue;
            AppDRx dec(opts);
            dec.cw02_filter = true;
            auto x = dec.run(y, kSampleRate);
            log.push_back({shift, dec.cw02_frames, x});
            if (!x.wid.checksum_ok) continue;
            if (x.wid.waveform != 0 || x.wid.interleaver != 1 || x.wid.constraint != 7) {
                conflict = true;
                continue;
            }
            if (!(dec.cw02_frames & (dec.cw02_frames-1))) continue;
            if (!x.payload_attempted || !x.eom || x.bytes.empty() || x.eom_bit != 8*long(x.bytes.size()))
                conflict = true;
            if (choice < 0) choice = int(log.size())-1;
            const auto& first = log[choice].rx;
            if (first.bytes != x.bytes || first.wid.raw != x.wid.raw ||
                !(std::abs(x.data_start_sample-first.data_start_sample) <= 24.)) conflict = true;
        }
        return conflict ? -1 : choice;
    };
    const auto begin = thread_ns();
    auto base = AppDRx(RxOptions{}).run(audio, kSampleRate);
    const auto midpoint = thread_ns();
    rusage u{}, v{};
    if (getrusage(RUSAGE_SELF, &u)) return 5;
    const auto before = thread_ns();
    const int chosen = retry(audio, base, alt);
    const auto after = thread_ns();
    if (getrusage(RUSAGE_SELF, &v)) return 5;
    for (unsigned char x : truth) std::printf("%02x", x);
    std::printf(" %lld %lld %ld %ld %d\n", midpoint-begin, after-before, u.ru_maxrss, v.ru_maxrss, chosen);
    auto print = [](int shift, unsigned mask, const RxResult& x) {
        std::printf("%d %u %d %ld %d %d %d %d %d %d %d %ld %d %d %d %.10f %s ", shift, mask,
                    int(x.acquired), std::lround(x.acq_time*kSampleRate), int(x.wid.checksum_ok),
                    x.wid.waveform, x.wid.interleaver, x.wid.constraint, x.wid.raw,
                    int(x.payload_attempted), int(x.eom), x.eom_bit, x.blocks_decoded,
                    x.wid_votes, int(x.count_parity_ok), x.data_start_sample,
                    x.preamble_shape.empty() ? "-" : x.preamble_shape.c_str());
        if (x.bytes.empty()) std::printf("-");
        for (unsigned char z : x.bytes) std::printf("%02x", z);
        std::puts("");
    };
    print(0, 0, base);
    for (const auto& a : alt) print(a.shift, a.mask, a.rx);
}

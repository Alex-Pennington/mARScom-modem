// SPDX-License-Identifier: GPL-3.0-or-later
// Trial decisions consume only audio. The generator, expected bytes and
// mode stay in main. A refused header cannot reach a filtered decoder.
        const auto before = thread_ns();
        auto input = audio;
        const int fit = arm == '1' ? cw01::subtract(audio, input) : 0;
        if (!fit && input != audio) return 4;
        AppDRx filtered(RxOptions{});
        filtered.cw02_filter = fit != 0;
        const auto first = filtered.run(input, kSampleRate);
        const bool fallback = fit && !first.eom;
        const auto r = fallback ? AppDRx(RxOptions{}).run(audio, kSampleRate) : first;
        const auto elapsed = thread_ns() - before;
        rusage u{};
        if (getrusage(RUSAGE_SELF, &u)) return 5;
        std::printf("%c %d %u %d %lld %ld", arm, fit, filtered.cw02_frames,
                    int(fallback), elapsed, u.ru_maxrss);
        for (const auto* result : {&first, &r}) {
            const auto& w = result->wid;
            std::printf(" %d %d %d %d %d %d %d %ld %d ", int(result->acquired),
                        int(w.checksum_ok), w.waveform, w.interleaver, w.constraint,
                        int(result->payload_attempted), int(result->eom), long(result->eom_bit),
                        result->blocks_decoded);
            if (result->bytes.empty()) std::printf("-");
            for (unsigned char x : result->bytes) std::printf("%02x", x);
        }
        std::puts("");
    }
}

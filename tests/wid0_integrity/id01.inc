// SPDX-License-Identifier: GPL-3.0-or-later
// Replaces only the trial loop body of the CW02 offline fixture.
        AppDRx rx(RxOptions{});
        rx.cw02_filter = arm == '1';  // observation only in this test build
        const auto before = thread_ns();
        const auto r = rx.run(audio, kSampleRate);
        const auto elapsed = thread_ns() - before;
        rusage u{};
        if (getrusage(RUSAGE_SELF, &u)) return 5;
        const auto& w = r.wid;
        const bool defined = w.checksum_ok && interleaver_params(w.waveform, w.interleaver);
        const bool undefined_skip =
            r.payload_skip_reason == "waveform/interleaver not defined at 3 kHz";
        std::printf("%c %lld %ld %u %d %d %d %d %d %d %d ", arm, elapsed, u.ru_maxrss,
                    rx.cw02_frames, w.raw, r.wid_votes, int(r.count_parity_ok),
                    r.superframes_seen, int(defined), int(undefined_skip),
                    int(r.data_start_sample >= 0));
        std::printf("%d %d %d %d %d %d %d %ld %d ", int(r.acquired), int(w.checksum_ok),
                    w.waveform, w.interleaver, w.constraint, int(r.payload_attempted),
                    int(r.eom), long(r.eom_bit), r.blocks_decoded);
        if (r.bytes.empty()) std::printf("-");
        for (unsigned char x : r.bytes) std::printf("%02x", x);
        std::puts("");
    }
}

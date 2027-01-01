// SPDX-License-Identifier: GPL-3.0-or-later
// Continues after the transmitter, channel and waveform write.
    const auto start = thread_ns();
    const auto stock = AppDRx(RxOptions{}).run(audio, kSampleRate);
    const auto mid = thread_ns();
    const bool retry = !stock.acquired && !stock.wid.checksum_ok && !stock.payload_attempted &&
                       !stock.eom && !stock.blocks_decoded && stock.bytes.empty();
    RxResult views[2];
    int hits[2]{}, windows[2]{};
    unsigned masks[2]{};
    if (retry) for (int i = 0; i < 2; ++i) {
        AppDRx rx(RxOptions{});
        rx.cw02_filter = true;
        rx.cw10_width = 256 << i;
        views[i] = rx.run(audio, kSampleRate);
        hits[i] = rx.cw10_hits;
        windows[i] = rx.cw10_windows;
        masks[i] = rx.cw02_frames;
    }
    const auto& a = views[0];
    const auto& b = views[1];
    const bool use = retry && a.eom && b.eom && !a.bytes.empty() && a.bytes == b.bytes &&
                     a.eom_bit == b.eom_bit && a.eom_bit == long(8*a.bytes.size()) &&
                     a.data_start_sample >= 0 && b.data_start_sample >= 0 &&
                     std::abs(a.data_start_sample-b.data_start_sample) <= 24;
    const auto finish = thread_ns();
    rusage u{};
    if (getrusage(RUSAGE_SELF, &u)) return 5;
    std::printf("%lld %lld %ld %d %d\n", mid-start, finish-mid, u.ru_maxrss, int(retry), int(use));
    print(0, 0, stock);
    for (int i = 0; i < 2; ++i) {
        std::printf("%d %d ", hits[i], windows[i]);
        print(0, masks[i], views[i]);
    }
    print(0, 0, use ? a : stock);
}

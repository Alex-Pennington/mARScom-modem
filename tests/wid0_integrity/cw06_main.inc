// SPDX-License-Identifier: GPL-3.0-or-later
    const auto begin = thread_ns();
    AppDRx receiver(RxOptions{});
    const auto stock = receiver.run(audio, kSampleRate);
    const auto mid = thread_ns();
    rusage u{}, v{};
    if (getrusage(RUSAGE_SELF, &u)) return 5;
    AppDRx::Cw06Trial arms[2];
    const auto before = thread_ns();
    const bool use = receiver.cw06_retry(stock, arms);
    const auto after = thread_ns();
    if (getrusage(RUSAGE_SELF, &v)) return 5;
    for (unsigned char x : truth) std::printf("%02x", x);
    std::printf(" %lld %lld %ld %ld %d %u\n", mid-begin, after-before, u.ru_maxrss, v.ru_maxrss,
                int(use), receiver.cw02_frames);
    print(0, 0, stock);
    for (const auto& a : arms) print(a.hits, a.windows, a.decoded);
    for (const auto& x : cw06_words)
        std::printf("%d %.12f %d %d %lld %lld %lld\n", x.arm, x.quality, x.alt, x.weak,
                    x.first, x.second, x.last);
}

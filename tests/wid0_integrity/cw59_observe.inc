// SPDX-License-Identifier: GPL-3.0-or-later
// The original receiver, including all output, has already finished.
// Inspect only the second 5120-sample word, without transmitted side information.
    const auto tick59 = thread_ns();
    AppDRx::Cw06Trial second59[2];
    const auto count59 = cw06_words.size();
    const bool eligible59 = stock.acquired && stock.wid.checksum_ok &&
        stock.wid.raw == 17 && stock.payload_attempted && stock.eom &&
        stock.eom_bit == 8*long(stock.bytes.size()) && stock.bytes.size() >= 10 &&
        (receiver.cw23_frames & (receiver.cw23_frames-1));
    if (eligible59) receiver.cw59_views(stock, 1, second59);
    const auto added59 = thread_ns()-tick59;
    if (getrusage(RUSAGE_SELF, &v)) return 5;
    std::printf("observer %lld %ld %d %ld %ld %ld %d %d %d\n", added59,
                v.ru_maxrss, int(eligible59), stock.end_sym, second59[0].decoded.end_sym,
                second59[1].decoded.end_sym, int(stock.end_by_input),
                int(second59[0].decoded.end_by_input), int(second59[1].decoded.end_by_input));
    for (const auto& a : second59) print(a.hits, a.windows, a.decoded);
    for (size_t i = count59; i < cw06_words.size(); ++i) {
        const auto& x = cw06_words[i];
        std::printf("%d %.12f %d %d %lld %lld %lld\n", x.arm, x.quality, x.alt, x.weak,
                    x.first, x.second, x.last);
    }

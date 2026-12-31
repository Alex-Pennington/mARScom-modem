// SPDX-License-Identifier: GPL-3.0-or-later
// Observer only. Do not edit the report, the time base or the busy interval.
if (index == 0 && eom_at >= 0) {
  const auto sync_template = psk_seq(std::vector<uint8_t>(kSyncSyms.begin(), kSyncSyms.end()));
  const auto pilot_template = probe_seq(+1);
  const long width = info_bits_per_block(m);
  const auto observe = [&](int offset) {
    const long block = 1 + (eom_at + offset) / width;
    const size_t count = size_t(block) * fpb;
    if (count > frames.size()) {
      std::fprintf(stderr, "unavailable %d %ld\n", offset, block);
      return;
    }
    const auto& terminal = frames.at(count - 1);
    const long next = terminal.pk + kProbeLen;
    const int base = terminal.pbase;
    const long needed = next + 2*kFrameLen + 80;
    extend_r(start2 + needed*kSps + 2*std::max(0L, long(base)));
    auto fit = [&](long symbol, int lo, int hi, const auto& reference) {
      double best = 0;
      for (int step = lo; step <= hi; ++step)
        best = std::max(best, probe_fit(r, symbol, base+step, reference));
      return best;
    };
    const long pilot = next + kDataLen;
    std::fprintf(stderr, "position %d %ld %ld %ld %ld %.12f %.12f %.12f\n",
                 offset, eom_at, width, block, next,
                 fit(pilot, -kEndSearch, kEndSearch, pilot_template),
                 fit(pilot + kFrameLen, -kEndSearch, kEndSearch, pilot_template),
                 fit(next, -40, 80, sync_template));
  };
  observe(0);
  observe(31);
}

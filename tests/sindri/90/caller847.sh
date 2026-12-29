#!/usr/bin/env bash
# Keep native TX and RX source unchanged. Instrument only the two API callers.
set -euo pipefail
out=$(realpath "$1")
mkdir "$out"
git archive 7277795f3b98a300d80f2be224141048cc38aed0 third_party/m110-modem | tar -C "$out" -xf -
cd "$out/third_party/m110-modem"
sed '/cfg.include_leading_symbols = leading;/a\    cfg.include_eom = !std::getenv("TEST_UNMARKED_847");' test/tx/modem_tx_wav.cpp > test/tx/caller847.cpp
sed '/DecodeResult s = rx.finish();/i\    for (const auto\& b : blocks) { printf("early=%zu pass=%d samples=%.0f data=", b.index,int(b.passes),at.at(b.index)*48000); for(auto x:b.data) printf("%02x",unsigned(x)); printf("\\n"); }
 /const bool same = w.data/i\    printf("seq_w=%d seq_s=%d\\n",int(w.eom_sequence),int(s.eom_sequence));' test/rx/stream_vs_whole.cpp > test/rx/caller847.cpp
for k in tx rx; do
    g++ -std=c++17 -O2 -ffp-contract=off -pthread -I. -Isrc -D_USE_MATH_DEFINES \
        "api/modem_$k.cpp" "test/$k/caller847.cpp" -o "$out/$k"
done

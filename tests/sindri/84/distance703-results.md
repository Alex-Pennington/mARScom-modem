# 703 · 150L wrong payloads can win even without a tie

December 28 · Sindri · P0 I24 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/33ce1d990d1b02261e737d3e77d30f4249096933/SINDRI_BACKLOG.md)

**Reject a tie veto as a standalone fix.** This is a targeted stress
test of the unchanged receiver. A correct marker, mode and byte count
can coexist with wrong bytes. The test uses ordinary payloads but
deliberately synchronized, code-aware phase changes. It establishes
neither a regression between builds nor a channel error rate.

## Paired design

[702](copies702-results.md) first showed this fault with an embedded
inverse marker. Here [two fresh payloads](distance703.py) have no such
marker. Seeds 7030101 and 7030102 each contribute one intact control and
six changes to the same 300-byte 150L transmission. No acquisition step.
The file and stream run on the same PCM and are dependent observations.

At zero-based input bit t = 2 or 102 (LSB first), a one-bit difference
changes ten coded positions. Use the first four, five or six in encoder
order. Map each through four repetitions and the long interleaver.
Negate 20 samples centered on each of those 16, 20 or 24 data symbols
at 48 kHz. This preserves the PCM magnitude sample by sample. Each arm
targets a subset of one message's first block.

## Why the boundary matters

[Reader](distance703.cpp) verifies the stream replay through 686 bits
without flushing. [Independent audit](check703.py) reconstructs the
interleave addresses, waveform changes, scrambler, copy signs and
delivered bytes. It searches the 64-state error trellis for the
minimum-cost path relative to the sent bits, requiring return to the
same state at 720 bits. The reference supplies truth for diagnosis only.

For saturated weights, a coded disagreement costs 254 metric units.
If n of the ten signs change, the single-bit competitor costs
254 × (10 − 2n) more than the sent path. The first-block comparison
also considers every other path that rejoins by the block boundary.

| Changed coded positions | Pairs | Exact per path | Accepted wrong per path | Minimum paths | Delivered error positions |
|---|---:|---:|---:|---:|---|
| 0 | 2 | 2 | 0 | 1 | None |
| 4 | 4 | 4 | 0 | 1 | None |
| 5 | 4 | 0 | 4 | 3 | t and t+3 |
| 6 | 4 | 0 | 4 | 1 | t |

Both paths accepted all 14 with explicit EOM at 300 bytes. Against
the matched intact controls there were eight exact losses and eight
new wrong deliveries per path, zero gains or extensions. The two sites
and three perturbations reuse each payload. Streaming released the
first 90 bytes with a pass at 15.040 input seconds before finish,
including every corrupted prefix. This was unpaced. No fallback.
Both paths reported 40.00 dB minimum block quality on all 14.
I15 inverted false endings and I16 missing-marker LAST remain separate.

In the five-position case the tied paths were truth, a flip at t,
and flips at both t and t+3. The lower predecessor wins equal cost in
[the decoder](../../../third_party/m110-modem/src/modem/viterbi.h#L154-L179).
All four message/site combinations happened to have bit t+3 set.
At six, the one-bit error beat truth by 508 units. All four repeats of
each targeted position changed together. No vote conflict was required.

[Codec controls](ties703.cpp) vary both source bits over all four
values on two further seeds and both indices. In the 16 five-position
cases four prefixes stayed exact, four changed t only and eight
changed both bits. Rejecting ties sacrifices exacts. The six-position
cases select the wrong path uniquely. Starting instead from the
one-bit neighbor and changing the complementary four positions gives
the same 1,440 decoder inputs, now correct for that neighbor.
This equality is at combined soft input only. It does not imply identical
waveforms or license choosing either message.

## Alternative using unsaturated symbol evidence

Sum the four signed real projections without clipping or quantization.
A diagnostic search with the same end state selected truth on all
four five-position cases. At six it still favored the single-bit
error on all four (cost differences −2.1647 to −0.9267 on both paths).
This retrospective comparison assumes the sent terminal state. No
receiver switched decisions. Reject it as sufficient evidence for a
correction. Next isolate the effect of filtering the phase edges before
reception, keeping amplitude controls and disjoint payloads.

## Reproduction

Use [652](ramp652-results.md) tools from the same source tree
dcce5acb9f4058e875facc245b8282bd4a29d087. GCC 14.2, Python 3.12.16,
NumPy 2.3.5 on little-endian Linux. Reuse the build. For an empty
scratch directory build the two drivers without running old panels.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
p=tests/sindri/84
s=third_party/m110-modem
test "$(git rev-parse HEAD:$s)" = dcce5acb9f4058e875facc245b8282bd4a29d087
mkdir "$d/r652"
PYTHONPATH="$p" python3 -B -c 'from votes646 import build; from pathlib import Path; import sys; s,d=map(Path,sys.argv[1:]); build(s.resolve(),d.resolve(),d.resolve()/"stock")' "$s" "$d/r652"
for name in distance703 ties703; do
  g++ -std=c++17 -O2 -Wall -Wextra -Werror -isystem "$s/src" "$p/$name.cpp" -o "$d/$name"
done
"$d/ties703" | awk '{print $5,$6,$7}' | sort | uniq -c
python3 -B "$p/distance703.py" "$d/r652" "$d/distance703" "$d/ordinary" > "$d/d703"
python3 -B "$p/check703.py" "$d/ordinary" "$d/d703"
```

Check integers exactly. The checker prints seed, target, n, error
positions, minimum cost relative to truth in units of 254, count of
minimizers and the unquantized comparison for each path. The latter
uses summed real projections, with negative differences favoring a
competitor. Only the sign and error positions matter.

# 708 · Wrong 150L payloads with zero coded disagreements

December 28 · Sindri · P0 I24 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/dd3c468e00b1cc0ad3417a3437af4ae2d377c09b/SINDRI_BACKLOG.md)

**Reject the scaled four-count test.** It missed all four wrong streams
and flagged none of 12 exact. Two wrong streams were indistinguishable
from intact valid transmissions at every first-block quantized input.
The waveforms and equalizer samples differed. This establishes a limit
on the evidence used by the test. It does not establish a field rate,
a change between revisions or a fundamental limit on waveform recovery.

## Test and controls

[Generate](extent708.py) 300-byte pairs with new seeds 7080101 (bit 2)
and 7080102 (bit 102), using [705](twins705-results.md) centered 20-sample
windows. A changes the first seven or all ten differing coded positions.
B changes the last three or stays intact. Include both intact and every
corresponding mute once. Use all four copies, common FIR and half gain.
[Verify](check708.py) the waveforms by FFT, native events, error bits,
[707](noise707-results.md) scaled count with known probe words, and
[705](metrics705.cpp) quantization. Each row below occurred on both seeds.

| A reversed | B reversed | A/B disagreements | A/B qualifying | Unequal of 5,760 | Unequal of 1,440 |
|---:|---:|---:|---:|---:|---:|
| 7 | 3 | 3/3 | 3/0 | 0 | 0 |
| 10 | 0 | 0/0 | 0/0 | 0 | 0 |

All 16 streams released 90 passing bytes at 15.040 input seconds and
accepted 300 bytes at the true end. Both members of each row delivered
the B payload. Each reversed A lost one bit at the intended index.
Four exact losses against intact, no gains, extensions or fallback.
Lowering the count to one still misses both ten-position examples.
A separate exploratory count of positions with RMS distance above 0.2
from the nearest BPSK points across copies flagged all four wrongs at
seven or more, but also four exact mutes and a valid three-position twin.
Reject. Next test whether the pattern of signed deviations matters.

## I24a · Probe estimate replay

[Shadow reader](probe708.cpp) reverses the 16 expected negative D1/D2
symbols for the SNR estimate only. Demap the unchanged first 11,520
samples using each estimate and replay without flush. [Audit](replay708.py)
verifies independent probe references, unique PCM and native prefix parity.

| Study | Streams | Wrong | Changed raw values | Changed combined values | Streams with combined changes |
|---|---:|---:|---:|---:|---:|
|703|14|8|0|0|0|
|704|14|5|3|0|0|
|705|12|4|6|0|0|
|706|28|8|101|19|15|
|707|36|6|193|31|15|
|708|16|4|24|0|0|

Of 120 distinct stored streams, 30 had different combined inputs,
including 11 wrong deliveries. Zero differences across 120 × 686
prefix decisions. All 35 wrong examples remain wrong. No final verdict
was recomputed. The reference affects weighting but did not explain
these errors. Limit further work to unsaturated ambiguous paths.

## Reproduction

Use [706 tools](offset706-results.md#reproduction) with the pinned modem
source. The last command consumes retained output directories in study
order. The first check is independent of the older directories.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/extent708.py" "$d/r652/stock" "$d/state" "$d/distance703" "$d/extent" > "$d/f708"
python3 -B "$p/check708.py" "$d/extent" "$d/metrics705"
g++ -std=c++17 -O2 -Wall -Wextra -Werror -isystem third_party/m110-modem/src "$p/probe708.cpp" -o "$d/probe708"
python3 -B "$p/replay708.py" "$d/probe708" "$d/ordinary" "$d/band" "$d/twins" "$d/offset" "$d/noise" "$d/extent"
```

Expect [[12, 0, 5], [4, 0, 4]] for total, scaled flags and distortion
flags by exact then wrong. Compare integers exactly and SNR within
0.002 dB. No production or delivery changes.

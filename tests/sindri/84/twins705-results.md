# 705 · Opposite correctness with identical 150L decoder inputs

December 28 · Sindri · P0 I24 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9bf2e82af0799347bfa673c8082976824a44de98/SINDRI_BACKLOG.md)

**All four disturbed pairs matched on all 1,440 combined first-block
inputs.** Each pair produced the same 300-byte message and accepted
explicit EOM on both streams. One was wrong by one bit. The first 90
bytes passed before finish at 15.040 input seconds. Among the 12
streams there were four wrong deliveries and eight exact, no extensions
or fallback. Relative to each source's intact control there were four
losses, zero gains. These are paired synthetic counterexamples on the
unchanged receiver. No field prevalence, recording result, timing or
revision regression is inferred.

## Construction

[Generate](twins705.py) two new 300-byte messages with no inverse marker,
seed 7050101 at bit 2 and 7050102 at bit 102. For each message create a
twin by flipping that one bit before transmission. The first source
undergoes sign changes at the first six of [703](distance703-results.md)'s
ten differing coded positions. The twin uses the complementary four.
Apply to all repetitions. Test 20 and 32 samples centered on each
symbol with the common [704 filter](band704-results.md) at half gain.
Each source also has a filtered intact control.

[Metric comparison](metrics705.cpp) uses only the first 11,520 equalizer
outputs. The table counts unequal quantized demapper values before
combining and unequal Viterbi inputs after combining. The ratio columns
use the six-position and four-position arms respectively.

| Seed | Width | Unequal of 5,760 | Unequal of 1,440 | First ratio | Twin ratio |
|---|---:|---:|---:|---:|---:|
| Both intact pairs, each | 0 | 40 | 10 | 0 | 0 |
| 7050101 | 20 | 0 | 0 | 1.002851 | 0.668500 |
| 7050102 | 20 | 0 | 0 | 1.002474 | 0.676886 |
| 7050101 | 32 | 6 | 0 | 1.006280 | 0.932458 |
| 7050102 | 32 | 4 | 0 | 1.004184 | 0.958276 |

A decision based solely on the combined first-block array cannot
distinguish the two members of any disturbed pair. The conclusion does
not extend to raw PCM, later blocks or external integrity information.

## Earlier evidence and decision

Re-encode the first 686 native decisions without flush. Separate
positions that disagree with the combined sign from positions that
agree. Each disturbed arm has four disagreements. Rotate each individual
equalizer output by the unit scrambler phasor, take its real projection
and sign it by the re-encoding. Divide the negated mean over all copies
of disagreements by the mean over all copies of agreements. Use zero
when none disagree. No reference bytes enter the score.

On 704 the filtered four-position exacts had ratios 0.674–0.702
and six-position wrongs 1.002–1.004. Flag above 0.85. This exploratory
screen caught all four wrong streams but also flagged two valid
32-sample twins, so reject it. The gap between 0.958276 and 1.002474
is retrospective. Next challenge it with timing and gain changes
before considering any decision rule. Nothing controls delivery.

## Reproduction

Reuse [704 tools](band704-results.md#reproduction). Run once in scratch.
The auxiliary 703 reader checks replay against native bytes and measures
truth for diagnostics. The score program has no truth input.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
g++ -std=c++17 -O2 -Wall -Wextra -Werror -isystem third_party/m110-modem/src "$p/metrics705.cpp" -o "$d/metrics705"
python3 -B "$p/twins705.py" "$d/r652/stock" "$d/state" "$d/distance703" "$d/twins" > "$d/f705"
python3 -B "$p/check705.py" "$d/twins" "$d/metrics705"
```

[Independent checks](check705.py) verify payloads, interleaving, PCM by
FFT convolution, event order, exact error locations and complex
projections. Expect the table, integer counts exact, ratios within
0.000001. Columns after seed and width give disagreement count, ratio,
flag for each source and the two unequal counts. Unit rotations use
full trigonometric values. The three-decimal constellation table
changed ratios by about 0.000014 in a check and was excluded.

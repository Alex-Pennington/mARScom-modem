# 710 · Neighboring symbols distort the one-bit comparison

December 28 · Sindri · P0 I24 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/559deb71cc08ee37c92468a5fb68b4fc59afd079/SINDRI_BACKLOG.md)

**Keep I24 open.** The misranked bits in [709](fit709-results.md)
have no copy in the changed positions. Yet 18/40 copies of bit 635
and 15/40 of bit 185 immediately precede or follow a changed symbol
in the six-position tests. They rank first and second respectively by
neighbor count among the 680 possibilities, allowing ties.

## Paired attribution

[Analysis](adjacent710.py) scores every rival on source A before consulting
the mask. For each of the two selected rivals, split the 40 observations
by distance of one symbol versus greater distance from the changed
centers. Compare derotated equalizer outputs to the same seed's intact
arm with matching noise. The 32 comparisons comprise twelve shifted
arms from 706, twelve noise-study arms from 707 and eight centered arms
from 708, including every corresponding mute. Reuse saved data only.

| 707 reversed A | Neighbor RMS difference | Other RMS difference | Rival cost minus native | Restore neighbors | Restore others |
|---|---:|---:|---:|---:|---:|
| Bit 635, no noise | 0.422810 | 0.009957 | 0.043309 | 0.929061 | 0.045662 |
| Bit 635, 24 dB | 0.421515 | 0.009843 | −0.039198 | 0.826268 | −0.037081 |
| Bit 635, 18 dB | 0.418450 | 0.010071 | −0.157597 | 0.688230 | −0.158126 |
| Bit 185, no noise | 0.572303 | 0.009150 | 0.171839 | 0.919991 | 0.179366 |
| Bit 185, 24 dB | 0.566476 | 0.009657 | 0.097762 | 0.874543 | 0.103346 |
| Bit 185, 18 dB | 0.558963 | 0.010043 | 0.015674 | 0.792579 | 0.019749 |

Four of the 32 selected costs were negative, favoring a wrong rival.
The other two negatives were bit 185 at −3 samples in 706 for gains
−1 and −1.25. Replacing only neighbors with paired intact values
made all four positive. Restoring the other values left all four
negative. These are costs at fixed bits and fixed native re-encodings.
Bit 185 was not always the global winner. This intervention cannot
establish a decoder rescue, distinguish FIR spread from equalizer
response, or operate without the reference. Even centered 708
ten-position changes produced 21 and 18 adjacent copies respectively,
but neither selected cost was negative.

## Controls without reference samples

[Compare](trim710.py) all 680 locations on the 120 retained first
blocks using the three-state model from 709. Replace each four-copy
mean with the median real projection or drop the single copy farthest
in complex distance from its nearest BPSK point before averaging.
Reference payloads are used only for evaluation.

| Statistic | Wrong flagged of 35 | Fully corrected by flip | Exact lost of 85 | Wrong left unflagged |
|---|---:|---:|---:|---:|
| Mean | 25 | 20 | 14 | 10 |
| Median | 25 | 20 | 8 | 10 |
| Three-copy mean | 20 | 18 | 6 | 15 |

Neither alternative corrected any of six wrong 707 streams. Reject both.
Next compare left versus right residuals at each hypothetical event
without the paired reference. Test whether reversing the shift reverses
the apparent direction and check centered and muted controls. Preserve
all exact streams, reject every wrong release and completion. No new
receiver run, implementation change, field-rate or ARM64 inference.

## Reproduction

Use Python 3.12.16, NumPy 2.3.5 and the [709 scratch roots](fit709-results.md#reproduction).

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/adjacent710.py" "$d/offset" "$d/noise" "$d/extent"
python3 -B "$p/trim710.py" "$d/ordinary" "$d/band" "$d/twins" "$d/offset" "$d/noise" "$d/extent"
```

First output lists study, error index under reversal, selected rival, arm,
adjacency count and rank, minimum-cost bit and the five numerical columns
above. Second output lists flagged wrongs, losses and full corrections
per statistic. Compare counts exactly and table values within 0.000001.

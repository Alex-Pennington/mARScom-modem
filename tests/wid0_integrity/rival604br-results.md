# 604br · Why the high-SNR rival wins

December 30 · Sindri · I01 / I04 / R03 · Preliminary shadow diagnostic.
Use the [paired test](fresh604bq-results.md#next-check-604br) on
30126412. Native soft scoring ranks truth first throughout. The
experimental score favors 138 other words over truth in high block 4.
Removing one term never restores that word. Reject a single-term
explanation. No native delivery was changed.

For each block, select the highest scoring **incorrect** native-list
word at +8 dB and hold its bits fixed at −3 dB. Ranks are truth / rival,
one-based. Margins subtract truth. Fitted margins divide by mean truth
energy across fingers. Native margins are in unnormalized soft units.

| Block | dB | Rival bit errors | Native ranks | Native margin | Fitted ranks | Fitted margin |
|---|---:|---:|---|---:|---|---:|
| 4 | +8 | 12 | 1 / 172 | −1991.89 | 139 / 1 | +0.028612 |
| 4 | −3 | 12 | 1 / 1444 | −18871.96 | 1 / 968 | −0.268266 |
| 6 | +8 | 3 | 1 / 18 | −41778.85 | 1 / 2 | −0.184946 |
| 6 | −3 | 3 | 1 / 43 | −37957.91 | 1 / 8 | −0.126451 |

Only the low block 4 list lacks its fixed rival. That row ranks the
1,536 proposals plus the absent rival for comparison. The stratified
list retains 24 per terminal state, so absence need not mean that
all 1,536 score higher. Block 6 retains the same sign across levels.

## Weighted contributions and sensitivity

| Block | dB | Energy 4 | Phase 4 | Phase 7 | Phase 9 | Phase 11 |
|---|---:|---:|---:|---:|---:|---:|
| 4 | +8 | −0.000270 | −0.001411 | +0.007350 | +0.001094 | +0.021850 |
| 4 | −3 | −0.000175 | −0.000797 | −0.068633 | +0.000200 | −0.198862 |
| 6 | +8 | −0.001816 | −0.000090 | −0.020763 | +0.000077 | −0.162354 |
| 6 | −3 | −0.001943 | +0.001408 | −0.019778 | −0.000501 | −0.105637 |

Phase 11 supplies the largest swing. Without it the high block 4
rival still wins head to head by about 0.006762. Exploratory reranking
of the original list with each term zeroed in table order gives
truth ranks 133, 148, 211, 133 and 310. Dropping phase 11 also
loses the high block 6 control. Removing both phase 7 and phase 11
flips the fixed high block 4 comparison but leaves truth at rank
688 and loses the other three controls. Rival substitution matters.
No weights were refitted and no new acceptance rule was tested.

## Remaining words and reproduction

[The other 18 words](control604br.py) all rank truth first under
both scores. Across the [604bq](fresh604bq-results.md) aligned subset,
native proposals with native scores give 22/22 exact, native proposals
with the frozen fit give 21/22 and center proposals with that fit give
18/22 before ascent. The 22 words come from four aligned signals,
including two levels of one seed. Four unaligned signals remain
unscored. This comparison cannot estimate independent delivery risk.

Reuse the 604bq scratch directory and 604ax inputs from the linked
reproduction. [The paired comparison](rival604br.py) independently
checks all soft scores against the coded bits and both fitted vectors
against scalar accumulation. Require exact ranks and bit counts,
native margins within 0.01 and fitted terms within 0.00001.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/rival604br.py "$D" "$SOURCE604AX"
python3 -B tests/wid0_integrity/control604br.py "$D" "$SOURCE604AX"
~~~

## Next check 604bs

Sindri, P0 I01 / I04 / R03. On the five archived −3 dB words
and their five matched +8 dB controls from [604bj](split604bj-results.md),
use native masks and the recorded first labels for the same width-24
native list. Verify the reconstructed soft vector and native best.
Partition the weak failures into absent truth, truth present but
outranked by both scores, and fitted recovery. Compare with the two
known wrong center agreements. Require a distinct weak recovery with
no new wrong or lost exact control to pursue native-list reranking,
and retain the 604br high block 4 counterexample as a veto on any
unconditional change. No new waveforms or tuning.

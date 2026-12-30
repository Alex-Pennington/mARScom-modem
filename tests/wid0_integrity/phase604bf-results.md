# 604bf · Phase terms remove the finite obstruction but the fit fails transfer

December 30 · Sindri · P0 I01 / I04 · Preliminary [phase test](exact604be-results.md#next-check-604bf).
**Reject the discovery fit.** On exact control 4906350 five wrong
words outscore truth. On separate 29126415 block 4 at −3 dB,
88 do. The fit beats all blind rivals on the three discovery blocks
when truth is inserted for scoring. None of those lists contains
truth. There is no demonstrated recovery or receiver regression.

The [comparison](phase604bf.py) uses the same blind rivals as 604be.
For each word and finger sum the real part of the selected complex
sample times the conjugate at each earlier lag 1–8, without wrapping.
Multiply each pair by (9 − lag)/36. Append these 15 phase-sensitive
sums to the 15 raw energy sums. Subtract truth and divide the whole
row by mean truth energy across fingers. Minimize the maximum rival
margin over nonnegative weights summing to one. Negative means
truth could win this finite comparison. These are normalized
score differences, not probabilities or delivery rates.

| Optimization set, fitted separately | Worst rival margin |
|---|---:|
| Three discovery | −0.089503 |
| Three controls | −0.127352 |
| All six | −0.071787 |
| Separate five −3 dB | −0.069499 |
| Separate five +8 dB | −0.485599 |

A [second check](freeze604bf.py) uses only discovery data to fit,
then keeps the weights fixed. Nonzero coefficients are energy 4
at 0.03968777 and phase 4, 7, 9, 11 at 0.05615664, 0.43131515,
0.10826257 and 0.36457787 (zero-based). The full precision solution
was used. Reject on any nonnegative rival margin.

| Source / block | Rivals ahead | Worst margin | Paired +8 dB worst margin |
|---|---:|---:|---:|
| 4803156 / 1 | 0 | −0.113228 | — |
| 4904881 / 0 | 0 | −0.103503 | — |
| 4906350 / 9 | 5 | +0.029826 | — |
| 29126412 / 3 | 0 | −0.065226 | −0.550480 |
| 29126415 / 0 | 0 | −0.064702 | −0.334061 |
| 29126415 / 4 | 88 | +0.119601 | −0.207184 |
| 29126416 / 2 | 0 | −0.015368 | −0.397447 |
| 29126417 / 0 | 0 | −0.071040 | −0.414641 |

All five +8 dB cases have zero rivals ahead. The two blocks from
29126415 share one input. Discovery fitting uses known answers.
No release, substitution or ARM candidate. These comparisons cannot
establish failure of every phase weighting.

After [604be setup](exact604be-results.md), require exact counts,
margins within 0.00001 and successful direct-sum checks.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/phase604bf.py "$SOURCE604AX" "$LABELS604AO"
python3 -B tests/wid0_integrity/freeze604bf.py "$SOURCE604AX" "$LABELS604AO"
(cd tests/wid0_integrity && python3 -B -m unittest test_phase604bf)
~~~

## Next check 604bg

I01, Sindri. Challenge the phase family with rivals that use phase
information. Generate closed paths from the existing first and
refined labels at center timing, two per start. Keep the 604bf
discovery weights fixed for the first check. Then test whether any
common weighting clears the expanded rival set on all six sources.
Record coverage separately. Reject a family only on a positive
lower bound. No substitution or new waveforms.

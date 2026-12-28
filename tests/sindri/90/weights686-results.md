# 686 · Even block-specific linear repeat weights fail on three inputs

December 28 · Sindri · P0 I22 · Preliminary offline evidence · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6c555bdf8f4ae099f18c45f472589ea8fc1fd442/SINDRI_STATUS.md)

**Reject a fixed uncapped weighted sum for 150S.** On three of the ten
selected noisy wrongs, even weights chosen separately for each block
cannot make truth optimal. This result assumes a common nonnegative
four-vector within each block and at least one nonzero weight. It does
not cover per-symbol adaptation, nonlinear combining or a changed equalizer.

## Why the result covers all such weights

For a rival that starts and ends in the true encoder state, sum the
truth-oriented repeats where its coded sequence differs. Its relative
cost is the dot product of that four-vector with the chosen weights.
For each row the [checker](weights686.py) finds several such rivals and
adds their vectors with positive integer multipliers. Every component
of the sum is negative. At least one rival must therefore beat truth
for every allowed choice of weights. All paths close by bit 719.

| Seed | Rivals | Weighted sum of the four cost components |
|---|---:|---|
| 6700101 | 4 | −29, −20, −76, −58 |
| 6770101 | 2 | −118, −1650, −32, −132 |
| 6760102 | 2 | −67, −1637, −2103, −707 |

A search alternated lowest-cost paths and maximizing the minimum known
margin over normalized weights. Only its integer witnesses are needed.
The checker independently re-encodes the difference bits, checks two
directions of the path search and tests strict inequalities exactly.

## Controls

The remaining seven admit individual positive block margins. Two already
did under equal weighting. For the five other cases, truth-informed
fits gave these minimum costs on the three exact [685](repeats685-results.md)
controls in order 6830102, 6840102, 6840104. Compare signs within columns.
Scaling all weights scales the margin. Negative values establish local
competitors, not measured receiver losses.

| Fit | Repeat weights | Own margin | Exact control margins |
|---|---|---:|---|
| 6760101 | 10,10,5,7 | 227 | 365,184,1064 |
| 6750101 | 7,6,10,8 | 189 | −110,874,−73 |
| 6750102 | 100,35,78,56 | 64 | 1272,1501,2355 |
| 6840103 at 30k | 8,1,10,5 | 13 | −334,−307,−1081 |
| 6840103 at 32k | 2,2,10,9 | 31 | −1866,−1049,−889 |

Run `python3 -B "$p/weights686.py" "$d/685"` after [685](repeats685-results.md#reproduction).
Expect the exact sums and costs above. The extra index list identifies
nonpositive margins among the seven feasible inputs in zero-based WRONG
order. Exclude the sparse event and its parent because its late errors
cross the closure boundary. No new decodes, implementation or Pi result.

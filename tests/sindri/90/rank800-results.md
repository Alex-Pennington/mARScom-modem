# 800 · Ranking the four 150S repeats by magnitude still fails

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e49ff8ab55896aaf00ea9ca205cbe8f45de85430/SINDRI_STATUS.md)

**Reject fixed nonnegative rank weights before uncapped addition.**
On 6760102 alone two closed rivals rule out every nonzero choice.
Order the four observations at each coded position by increasing
absolute value. Within ties use the signed mean at each tied rank.
Multiply by 12 to keep everything integral. Reversing truth orientation
leaves the order unchanged.

| Search weights | Weakest | Second | Third | Strongest |
|---|---:|---:|---:|---:|
| 1,1,1,1 | 648 | −1164 | −7536 | −1980 |
| 2,0,1,1 | −1404 | −768 | −8568 | 1320 |
| Sum | −756 | −1932 | −16104 | −660 |

Each row above the sum gives signed costs by rank for a fixed rival.
With any allowed weights the sum of the two weighted costs is
negative, so at least one rival beats truth. Equal weights kept
positive margins on two of ten noisy wrongs and all three exact
controls. Dropping the strongest or using only the strongest left
zero positive margins on either group. No decoder was changed.

## Does sign disagreement locate the competing path?

Mark a coded position if at least one repeat is positive and another
negative. This requires no truth. Score against positions flipped by
the cheapest closed rival to truth under equal uncapped weights.
The target is local competition, even when the rival loses.

| Selected block 7 releases | All positions marked | Rival positions marked | Other positions marked |
|---|---:|---:|---:|
| Ten noisy wrongs | 1361/1800 | 196/216 | 1165/1584 |
| Three exact controls | 392/540 | 38/40 | 354/500 |

The mark covers 90.7% of rival positions on the wrong releases,
but also 73.5% outside the rival. Exact controls show similar
concentration. Reject blanket localization by disagreement alone.
No independent-case rates are implied. Two releases share a seed.
As in [798](shape798-results.md), exclude the sparse crossing.

Run `python3 -B "$p/rank800.py" "$d/685"` after
[685](repeats685-results.md#reproduction). Expect exact integers,
including agreement on each path cost after re-encoding.

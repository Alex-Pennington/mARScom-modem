# 604fw · The center finger alone favors the 17-bit error

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Frozen test](union604fv-results.md#next-check-604fw) · [Probe](terms604fw.py)
· [Reconstruction tests](test_terms604fw.py)

**4808152 uses only the center finger throughout word 2.**
Removing side contributions cannot reverse the ordering on
this word. It also turns the unique correct proposal on 4902794
into a three-way choice. Reject center-only scoring.

## Where the margin comes from

For each word, separate [604ft](held604ft-results.md)'s fit
term, twice the real component of observation times conjugate
gain, from the squared gain penalty. Compute truth minus the
17-bit rival on the same stored correlations. The fit term
favors truth by 274.033498, but truth incurs 333.550433 more
penalty, leaving a margin of −59.516936 in correlation energy
units. All 40 center selections contribute. No side terms enter.

| Held-out fold | Margin against this rival | Truth rank by score omitting this fold | Rivals dominating truth after omission |
|---|---:|---:|---:|
| 0 | −164.1663 | 2 | 1 |
| 1 | −44.6196 | 2 | 1 |
| 2 | +232.6354 | 11 | 8 |
| 3 | −83.3664 | 13 | 7 |

Omitting fold 0 or 3 reverses this particular pair, yet another
rival still dominates truth. No single omission restores coverage.
Remove only a fold's contribution to the score, with gains,
training proposals and counts held fixed. This is a sensitivity
test on dependent observations.

## Controls and limits

| Seed | Original set size | Center only | Dropping folds 0 / 1 / 2 / 3 |
|---|---:|---:|---|
| 4800329 | 4 | 1 | 5 / 5 / 3 / 2 |
| 4909562 | 3 | 3 | 6 / 4 / 4 / 3 |
| 4808152 | 5 | 5 | 4 / 5 / 3 / 6 |
| 4802150 | 1 | 1 | 1 / 1 / 1 / 1 |
| 4902794 | 1 | 3 | 1 / 1 / 1 / 3 |
| 4905700 | 1 | 1 | 1 / 1 / 1 / 1 |

Only 4808152 loses truth throughout. Center-only helps 4800329
but costs uniqueness on 4902794. No wrong singleton occurred.
Two exact controls only offer a single word. No delivery effect
or independent safety estimate. Keep all release protections.

## Reproduction

From tests/wid0_integrity use the [604fu environment](front604fu-results.md#reproduction)
and optional export arguments. The analysis reused those six
observations. The public probe regenerates them.

~~~sh
python3 -B -m unittest test_terms604fw test_union604fv test_front604fu
python3 -B terms604fw.py
~~~

Eight tests passed. The decomposed totals match the original
score for every proposal within 1e−8.

## Next check 604fx

Sindri · P0 I01 / R03. Can any common real multiplier between
zero and one on the gain estimate keep the truth undominated
on all six words while preserving the three exact singletons?
Use the fit and squared penalty terms to intersect the exact
linear constraints after removing the positive common factor.
Check zero separately, handle equal counts and score ties,
and verify limiting rivals directly. Bound feasibility only.
No data-fitted coefficient or receiver change.

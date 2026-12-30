# 604ax · Correct labels alone cannot recover the three missing words

December 30 · Sindri · P0 I01 / I04 · Preliminary [proposal check](joint604aw-results.md#next-check-604ax).
**Reject stock as a third training source.** It offers zero exact
repairs on the three missing words and would propose a 24-error
word on exact control 4906350. No substitutions ran. Even perfect
training labels leave truth below first within its own trellis
start on all three. Incorrect teachers and selection across start
states cannot fully explain these errors.

| Seed / block | Stock errors | Union A / B | Union trained from stock | Correct labels, union / native errors | Correct labels, union / native truth rank within start |
|---|---:|---:|---:|---:|---:|
| 4803830 / 9 | 19 | 18 / 22 | 14 | 26 / 26 | 17218 / 17218 |
| 4802302 / 4 | 23 | 13 / 25 | 25 | 8 / 8 | 144 / 144 |
| 4905275 / 1 | 23 | 17 / 14 | 17 | 14 / 14 | 14 / 14 |
| 4803156 / 1 | 23 | 0 / 0 | 0 | 0 / 16 | 1 / 1 |
| 4904881 / 0 | 6 | 0 / 0 | 0 | 0 / 0 | 1 / 1 |
| 4906350 / 9 | 0 | 24 / 17 | 24 | 24 / 21 | 10 / 4 |

The [observer](source604ax.py) reads the stock arm only and
requires each normalized archive match. Reconstruct native refinement
and both existing union proposals exactly from recorded correlations.
First and refined decisions supply A and B respectively. Apply truth
only after decoding. The [rank calculation](coverage604ax.py) counts
strictly superior paths with the same initial and final state. Rank
one within a start does not imply a global win, as 4803156 shows.
With correct labels, a list of 24 per start would still omit two
targets. No claim that a blind list includes the third. No new
independent case, timing intervention or ARM candidate.

After [603 setup through order523](lineage603-results.md#reproduction)
with NumPy 2.3.5, keep all saved arrays in fresh external scratch.
Require exact table and assertions.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/source604ax.py" "$PWD/wid0-exports" source604ax
python3 -B "$PYTHONPATH/coverage604ax.py" source604ax
~~~

## Next check 604ay

Sindri, I01. Test whether the coherent gain window spans a local
phase change. Use only the six saved observations. Separate earlier
and later neighbors in the existing eight-symbol triangular
window, normalizing by the available weights and assigning zero
where none exist. Compare the full, earlier-only and later-only
global winners with correct labels and original first-pass labels.
Require exact reconstruction of the full-window controls. Reject
one-sided training as a general explanation unless the same side
recovers all three missing words without losing either successful
union control. Keep the adverse control separate. Diagnostic only.

# 1036 · Two repeats can each flip a fixed comparison

December 29 · Sindri · P0 I22-P · preliminary Playback.
[1035 design](rival1035-results.md#next-diagnostic-1036). Keep the
exact four-repeat half path and the omit-0 half rival fixed on
9680101. Replace one stock column with half or reverse one half
column to stock. Cost gaps above zero favor the exact path. Drop
each of the 16 differing coded positions in turn after summation.

| Half columns | Raw gap | Clipped gap | Clipped gap range after one deletion |
|---|---:|---:|---:|
| None | −276 | −234 | −454 to 20 |
| 0 | −318 | −298 | −502 to −44 |
| 1 | −154 | −130 | −362 to 124 |
| 2 | 36 | 36 | −200 to 264 |
| 3 | 96 | 96 | −112 to 314 |
| All | 488 | 488 | 312 to 634 |
| Except 0 | 530 | 530 | 308 to 716 |
| Except 1 | 366 | 366 | 178 to 494 |
| Except 2 | 176 | 176 | 2 to 384 |
| Except 3 | 116 | 116 | −90 to 290 |

Either 2 or 3 alone suffices for positive raw and clipped gaps.
Neither is necessary. Both single-column wins are sensitive to one
site, whereas the full half margin stays positive. The omit-1 rival
differs at 30 sites and loses throughout, minimum clipped margin
after deletion 1680. The exact 9680102 paths coincide and always tie.
Reject attribution to one required repeat. This is a fixed comparison
within one trace and says nothing about other paths winning.

After 1035 run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/influence1036.py "$D/obs1033"`.
[Driver](influence1036.py) checks direct cost equality. Require exact
table. Masks encode half columns with bit zero for repeat 0.

## Next diagnostic 1037

Decode those same ten mixtures, with paths free to change. On 9680101
test whether a positive clipped gap predicts exact rolling and terminal
payloads. Require exact 9680102 throughout. Check the two individual
substitutions 2 and 3 against both 1003 noisy traces and their intact
controls for transfer. No parameter search or delivery rule.

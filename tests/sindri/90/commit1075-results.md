# 1075 · A strict cost reversal one step after release

December 29 · Sindri · P0 I22 Playback · Preliminary [forced prefix check](rival1074-results.md#next-check-1075).

On 10500102 fix bit 637 separately to zero and one. Minimize cost
over all states under each constraint, retaining both histories.
Gap is cost of one minus cost of zero. Both terminal and rolling
bits were checked against the existing decoder model. The [driver](commit1075.py)
cross-checks release costs with a separate forward pass.

| Eighths | Columns | Rolling / terminal | Gap at 671 | First permanent preference for zero | Final gap |
|---|---|---|---:|---:|---:|
| 5 | 01 | 0 / 0 | 18 | 649 | 130 |
| 5 | 03 | 0 / 0 | 336 | 647 | 450 |
| 6 | 01 | 1 / 0 | −2 | 672 | 122 |
| 6 | 03 | 0 / 0 | 364 | 647 | 470 |

At 6/8 on 01 the gap runs +4, +4, −2, +48 from steps 669–672.
Reject a tie explanation. One additional step reverses this bit,
but the terminal path itself still has seven errors. These costs
compare best constrained paths, distinct from the cost of the
assembled rolling word in 1074. Single artificial stress input.
No recommendation to change the lag.

After [1050 setup](fresh1050-results.md#reproduction), require exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/commit1075.py "$D/cache1050"
(cd tests/sindri/90 && python3 -B -m unittest test_commit1075)
~~~

## Next check 1076

Compare lag 34 to 35 across all 14 projections at 5/8 and 6/8
and intact 8/8 on this trace. Test whether restoring bit 637 restores
the seven-error rival to the intersection. Count all other changes
and require agreement at lag 34 with the existing implementation.
Keep timing and emission unchanged in the receiver.

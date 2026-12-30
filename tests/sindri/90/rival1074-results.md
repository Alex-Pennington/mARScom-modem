# 1074 · One early bit removes support for a competing word

December 29 · Sindri · P0 I22 Playback · Preliminary [frozen test](cross1073-results.md#next-check-1074).

On saved 150S trace 10500102 the same seven-error payload shares
the intersection with truth at 2/8, 3/8, 4/8 and 5/8. At 6/8 only
truth remains. Across the five levels the competing payload wins
6, 6, 5, 5 and 3 of 14 projections. Each group requires a projection
that retains its designated stock column. At 6/8 only 03, 13 and 23
support the competitor. All three change column 3, leaving that group
without support.

| Eighths | Projection lost | Seven minus truth before → after | Rolling winner errors |
|---|---|---|---:|
| 3 → 4 | 023 | −4 → +30 | 0 |
| 5 → 6 | 013 | −4 → +8 | 0 |
| 5 → 6 | 01 | −74 → −60 | 8 |

**Reject the sign-crossing explanation for 01.** Lower cost wins.
At 6/8 its rolling output costs 658 more than the seven-error word
and 598 more than truth. Tracing back at the end still gives the
same seven-error word at both 5/8 and 6/8. At 6/8 only bit 637
differs between the rolling and terminal words, changing ten coded
positions. The receiver commits this bit at step 671 with 34 steps
of lookahead. At 5/8 the two words agree throughout.

The [driver](rival1074.py) scales only steps 657–663 and checks
differences against direct re-encoding. The apparent return to a
unique correct answer depends on a worse rolling decision. One
artificial stress trace cannot establish a delivery gain or support
an acceptance threshold. No receiver edits.

After [1050 setup](fresh1050-results.md#reproduction), require exact
counts, costs, identities and differing position.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/rival1074.py "$D/cache1050"
~~~

## Next check 1075

For 01 at 5/8 and 6/8 trace the minimum costs with bit 637 fixed
each way at step 671 and through the first permanent preference
for the terminal bit. Distinguish a tie from a strict early reversal.
Compare 03 as a retained control. Reproduce the rolling and terminal
bits exactly. Keep all release decisions fixed.

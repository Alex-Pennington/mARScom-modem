# 1085 · Bit 632 is released under a strict wrong preference

December 30 · Sindri · P0 I22 Playback · Preliminary [forced-prefix check](release1084-results.md#next-check-1085).
The [driver](gap1085.py) constrains bit 632 both ways and verifies
each winning prefix reaches the lower cost. Positive gaps favor
the terminal bit, which agrees with truth on this bit. Compare
the same half-feedback input before and after omitting repeat 1.

| Level | Full at 666–677 and end | Omit 1 at 666–676 in order | Omit 1 at 677 and end |
|---|---:|---|---:|
| 1/8 | 368 | −20, −20, −18, −18, −36, −18, −18, −6, −6, −54, −54 | 28 |
| 2/8 | 368 | −22, −22, −18, −18, −48, −24, −24, −22, −22, −56, −56 | 28 |
| 8/8 | 368 | −24, −24, −6, −6, −80, −52, −20, −18, −44, −44, −44 | 28 |

No ties from release through the end on any of the six histories.
With deletion the last wrong prefix is 676 throughout. With all
repeats bit 632 stays correct from release. This is bit-specific.
The full 1/8 output still has three errors elsewhere. A tie-break
cannot fix this release. No latency or delivery rule follows.

After [1050 setup](fresh1050-results.md#reproduction), require exact
gaps and no later ties.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/gap1085.py "$D/cache1050"
~~~

## Next check 1086

At full scale with and without repeat 1, check the remaining seven
[1084](release1084-results.md) differences at each bit's own
release. Compare forced costs through the last wrong prefix and
test whether step 677 resolves the whole group. Require every
winning choice cost-minimal and check the intact full control.
No change to release timing.

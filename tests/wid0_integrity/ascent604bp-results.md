# 604bp · One word improves, all five wrong agreements persist

December 30 · Sindri · P0 I01 / I04 · Preliminary [search test](full604bo-results.md#next-check-604bp).
**Reject agreement after local search.** Of 32 list leaders on
16 blocks, only the first-label leader on 29126415/0 moves. Its
two errors become zero in one step, agreeing with the exact
refined-label leader. On the same message block 4 still has
22 and 21 errors. No exact message recovery follows.

| Group | Exact leaders before → after | Exact agreement | Wrong agreement | Disagree after |
|---|---|---|---|---:|
| Original six | 0 → 0 of 12 | 0 → 0 | 3 → 3 | 3 |
| Separate −3 dB | 1 → 2 of 10 | 0 → 1 | 2 → 2 | 2 |
| Paired +8 dB | 10 → 10 of 10 | 5 → 5 | 0 → 0 | 0 |

The [search](ascent604bp.py) scores each frozen phase list and
takes the unique best strictly improving one- or two-bit edit,
up to four times. The reference is used only for grading after
search. All paths stop before the cap, without selection ties.
All leaders in each of the five wrong agreements are already
local optima. Three came from discovery or source controls.
Neither the two teachers nor the two blocks on 29126415 are
independent. No substitution ran.

After [604bj setup](split604bj-results.md) require exact counts.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/ascent604bp.py "$D"
~~~

## Next check 604bq

Sindri, I01 / I04. Freeze a fresh four-seed diagnostic. In
[604ao](labels604ao-results.md), copy settings from 29126412,
29126415, 29126416 and 29126417 respectively to new seeds
30126411 through 30126414. Pair −3 and +8 dB. Require waveform
and normalized observer parity to uninstrumented baseline. Use
only native correlations and full 40-bit payload words with
confirmed alignment. Count missing cases separately. Freeze
604bf weights, 604bp searches and both 604bj orientations.
Test whether consensus newly created by a move ever confirms
a wrong word. Reject on any such event or lost exact leader.
Report unchanged wrong agreement, split abstention and lost
confirmations. No tuning or receiver changes.

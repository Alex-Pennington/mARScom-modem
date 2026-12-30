# 604bj · Disjoint scoring removes wrong agreements but confirms no weak word

December 30 · Sindri · P0 I04 / I01 · Preliminary [split check](shared604bi-results.md#next-check-604bj).
The two full phase lists agreed on three wrong discovery or control
words and two wrong words on the separate −3 dB inputs. Scoring one
list on even positions and the other on odd positions produced only
abstentions on those eleven blocks, in both orientations. All five
paired +8 dB controls stayed exact. **Keep this as a diagnostic.**
The split never confirmed a weak correct word. No substitution,
delivery gain, independent risk estimate or ARM candidate.

| Blocks | Full shared score | Shared even | Shared odd | Shared even lags | Disjoint either way |
|---|---|---|---|---|---|
| Original six | 3 wrong | 1 wrong | 1 wrong | 2 wrong | 6 abstain |
| Separate five −3 dB | 2 wrong | 1 wrong | 2 wrong | 2 wrong | 5 abstain |
| Matched five +8 dB | 5 exact | 5 exact | 5 exact | 5 exact | 5 exact |

Remaining decisions abstain. Each orientation uses the same inputs.
The two 29126415 words share one seed. The [split](split604bj.py)
zeros excluded observations before scoring with 604bf weights,
retaining energy and pairs entirely within the selected positions.
Only identical unique leaders confirm. Compare words, even when
error counts coincide. [Shared scoring](parity604bj.py) applies
each subset to both lists. Summing those scores exactly retains all
energies and even lags, checked against the original lag breakdown.

| Seed / block | Wrong agreements, full / even / odd / even lags, in bit errors |
|---|---|
| 4803830 / 9 | — / — / — / — |
| 4802302 / 4 | 8 / — / — / — |
| 4905275 / 1 | 23 / 19 / 20 / 18 |
| 4803156 / 1 | — / — / — / — |
| 4904881 / 0 | — / — / — / — |
| 4906350 / 9 | 15 / — / — / 15 |
| 29126412 / 3 | 9 / — / — / 22 |
| 29126415 / 0 | — / — / 20 / — |
| 29126415 / 4 | — / — / — / — |
| 29126416 / 2 | — / 19 / 27 / — |
| 29126417 / 0 | 21 / — / — / 21 |

[Separate controls](controls604bj.py) use archived native inputs and
first labels, with refined decisions reconstructed from native soft
scores. At −3 dB only 29126415/0 and 29126417/0 contain truth in
the refined list, neither in the first. Across all eleven non-high
blocks **none has truth in both lists**. Thus a unique correct
agreement is impossible there. The shared fit and proposal stages
still use common information. A failure to reproduce wrong agreement
on one split cannot establish safety.

Use [604be setup](exact604be-results.md) outside Git. Require exact
tables. The last command stores temporary inputs outside the checkout.

~~~sh
export OPENBLAS_NUM_THREADS=1
D=$(mktemp -d)
python3 -B tests/wid0_integrity/split604bj.py "$SOURCE604AX"
python3 -B tests/wid0_integrity/controls604bj.py "$SOURCE604AX" "$LABELS604AO"
python3 -B tests/wid0_integrity/parity604bj.py "$SOURCE604AX" "$LABELS604AO" "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_split604bj)
~~~

## Next check 604bk

I04, Sindri. Test every balanced contiguous 20-symbol window
against its complement on the frozen lists. Rotate the mask through
40 offsets without wrapping the lag calculation. Reject general
disjoint scoring on any wrong agreement. Count lost exact controls
separately. Offsets are sensitivity checks on the same blocks.

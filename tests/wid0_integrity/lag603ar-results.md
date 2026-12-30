# 603ar · The delay sign changes the terminal byte decision

December 29 · Sindri · P0 I20 · Preliminary [signed lag check](paired603aq-results.md#next-check-603ar).

The [observer](lag603ar.py) reuses identical saved waveform bytes
within each pair, verifies the original 603af result and checks the
native detector returned zero. The 4902351 terminal block is 10.
The eligible excluded controls supplied the four nonzero lags.

| Samples | Both ranks correct | Fit lead | Prediction lead | Both leads pass |
|---:|---|---:|---:|---|
| 0 | No | 0.000453626 | 0.000531087 | No |
| −10 | No | 0.001536110 | 0.001595215 | No |
| −9 | No | 0.001216962 | 0.000023428 | No |
| +9 | Yes | 0.076768872 | 0.101343174 | Yes |
| +10 | Yes | 0.081902893 | 0.126194605 | Yes |

Neither preceding block 9 nor 4809155 damaged block 2 had unique
byte agreement at any of the five lags. On 4809155 the best marker
fit and prediction exceeded the received word at zero and both
negative lags. Both fell below it at +9 and +10. The two positive
lags pass this selected feasibility test. Choosing a lag by the known
answer would bias the result. The receiver already delivered 4902351
exactly and still delivered 4809155 wrong. No recovery or gate change.

After [603af setup](restrict603af-results.md) require exact choices
and leads within 0.000001.

~~~sh
python3 -B "$PYTHONPATH/lag603ar.py" "$PWD/wid0-exports" lag603ar restrict603af/probe
~~~

## Next check 603as

Use the immediately preceding decoded word alone to choose between
−10, −9, +9 and +10 by normalized fit at common support. Reject ties.
At the chosen lag require 4902351 correct with both leads and no
false pass on its preceding word or 4809155 block 2. Score each
negative from its own predecessor. Abstain without a predecessor. Check the seven other zero-delay
603ap interior blocks. This targets a missing peak only. Do not
replace measured lags or repeat the rejected 603n policy.

# 604au · Three exact proposals win at every timing offset

December 30 · Sindri · P0 I01 / I04 · Preliminary [selected comparison](hold604at-results.md#next-check-604au).
Keep the rule for a disjoint challenge. The [observer](timing604au.py)
compares stock S to union words trained from the first pass A and
refinement B. Collapse identical words. Switch only if the same
alternative wins strictly at all three offsets. Fit is descriptive.
Both alternatives use the same samples as stock. These are correlated
scores on six previously inspected words, with no receiver change.

| Seed / block | Errors S / A / B | Fit | Winners −1 / 0 / +1 | Choice | Minimum winning prediction margin over S |
|---|---|---|---|---|---:|
| 4805214 / 1 | 24 / 5 / 0 | B | B B B | B | 0.026159 |
| 4803830 / 9 | 19 / 18 / 22 | S | B S S | S | — |
| 4906208 / 4 | 20 / 0 / 17 | A | A A A | A | 0.025136 |
| 4906082 / 5 | 9 / 6 / 0 | B | B B B | B | 0.031899 |
| 4906350 / 9 | 0 / 24 / 17 | S | S S S | S | — |
| 4804290 / 4 | 0 / 0 / 0 | S | S S S | S | — |

All three available repairs selected. On 4803830 only the early
offset favored B (+0.004330), which would increase damage by three bits.
Neither control changed. Only 4906350 challenges the ranking with
distinct alternatives. Fit alone also separates this selected set.
No demonstrated timing advantage, independent recovery or delivery gain.
Both builds generated matching waveform hashes per case. All 12
normalized arms matched [604at](hold604at-results.md) archive records.

After [603bf setup](exposed603bf-results.md), use a new build directory.
Require the table exactly, margins within 0.000001 on local x86_64.

~~~sh
python3 -B "$PYTHONPATH/timing604au.py" "$PWD/wid0-exports" timing604au
python3 -B -m unittest test_timing604au
~~~

## Next check 604av

Sindri, I01 / I04. Freeze the third digest-ranked seed in each of
the eight −5 and −3 dB cells of 604at. Score every stock recovery
call inside the payload. Exclude marker calls. Add 4802051 and
4906577 from [604ar](repair604ar-results.md) separately as adverse
controls. Require waveform and normalized arm parity, at least one
exact damaged-word repair on the eight disjoint cases, zero exact
losses and no changes to another wrong word anywhere. Compare fit
alone descriptively. Stop promotion on any harm or no exposure.
No receiver changes. Even a pass needs fresh paired integration
and independent integrity checks.

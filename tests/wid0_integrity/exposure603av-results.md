# 603av · Correct terminal evidence can expose 26 earlier errors

December 29 · Sindri · P0 I20 · Preliminary [exposure check](scope603au-results.md#next-check-603av).
**Reject marker restoration.** All four archived stock records
reproduced locally on paired waveform bytes. Every actual output
remained incomplete. The [observer](exposure603av.py) only scored
hypothetical endings. No change to the frozen endpoint rule.

| Seed | Native lag | Fit / prediction byte leads | Both pass | Earlier payload |
|---|---:|---|---|---|
| 4809470 | +10 | 0.010603430 / 0.013370564 | Yes | 26 errors in block 4 |
| 4906352 | unavailable | ineligible | untested | identification failed |
| 4800183 | +10 | 0.004976506 / 0.005083589 | No | exact |
| 4900993 | +16 | 0.001876270 / 0.012738607 | No | exact |

The initial observer stopped on 4906352 because no SHORT trace
existed. One 96-byte fragment had been counted by byte length alone.
The [corrected scope](scope603au-results.md) requires identification
and enough decoded blocks. No replacement case. Keep this ID failure
separate from genuine prefix damage. The next diagnostic must preserve
the no-EOM verdict on the unidentified control.

None of the three preceding words passed. On 4809470 both scores
selected the true terminal byte. The conditional word's fit trails
the received word by 0.000022790 while prediction improves by
0.024159467. This is a failure of the byte-margin test in isolation.
Neither intact-prefix control produced agreement. No evidence for
safe restoration or for relaxing any other criterion.

After [603af setup](restrict603af-results.md), require identical
records, the table counts and absolute lead tolerance 0.000001.

~~~sh
python3 -B "$PYTHONPATH/exposure603av.py" "$PWD/wid0-exports" exposure603av
python3 -B -m unittest test_scope603au
~~~

## Next check 603aw

Trace 4809470 block 4 under stock, prediction and restricted union.
Compare first pass, refined, both training variants and final word
to locate the 26 errors. Require preservation of all four earlier
words and no new delivery. Compare matched clean-prefix controls
4800183 and 4900993 at their own penultimate words, retaining
4906352 as an identification exclusion. No automatic marker use.

# 603aq · The first zero-delay true endpoint fails the byte check

December 29 · Sindri · P0 I20 · Preliminary [frozen screen](damaged603ap-results.md#next-check-603aq).

Reject using these conditional byte scores to confirm genuine ends.
The [observer](paired603aq.py) traverses the 603af cell in archive order,
requiring both exported arms exact with zero recovery calls and one
last payload byte. It replays the corresponding draw order locally,
checks the uninstrumented trial record and measures detected delay.

All seven ARM-origin eligible records had a nonzero delay. Of eight
x86-origin eligible records the first two had nonzero delay. Stop on
the first eligible zero, 4902351. The remaining five were not tested.
No cell expansion. The trial retained all 51 bytes and EOM at bit 408.

| Block | Unique byte agreement | Fit lead | Prediction lead | Both margins |
|---|---|---:|---:|---|
| 9, preceding | No | 0.002366224 | 0.000813472 | No |
| 10, actual end | Yes, wrong byte | 0.000453626 | 0.000531087 | No |

The thresholds 0.009376469 and 0.007440090 would reject the correct
ending. Dropping them would expose wrong consensus. The frozen receiver
delivered correctly. A zero detected lag means no accepted second
peak, even though the simulated channel is dual path. No ARM estimate.

After [603af setup](restrict603af-results.md), require exact counts,
unchanged outputs and absolute lead tolerance 0.000001.

~~~sh
python3 -B "$PYTHONPATH/paired603aq.py" "$PWD/wid0-exports" paired603aq restrict603af/probe
~~~

## Next check 603ar

On 4902351 compare the zero-delay observer with signed lags
−10, −9, 9 and 10 samples seen on the excluded controls. Keep the
trial fixed. Require the transmitted final byte uniquely first under
both scores with both leads and no preceding false pass for at least
one lag. Check 4809155 block 2 separately at the same lags for false
agreement. Lags selected using truth cannot establish detector gains.

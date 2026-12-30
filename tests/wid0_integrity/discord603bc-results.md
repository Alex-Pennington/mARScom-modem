# 603bc · The final overwrite can invalidate an earlier agreement

December 29 · Sindri · P0 I20 · Preliminary [frozen test](partial603bb-results.md#next-check-603bc).
**Reject a warning based only on disagreement before recovery.**
The [observer](discord603bc.py) selects each remaining release
with an aligned, identified EOM and an incorrect final four-byte
fragment in a 5k+4 payload. It checks both normalized records and
uses the observed endpoint to split the 32 payload and eight marker
bits after reversing the circular packing.

| Seed | Arm | Final 32 errors | Marker byte errors | Earlier disagreement | Refined / train first / train refined distances to output |
|---|---|---:|---:|---|---|
| 4809615 | Stock | Missing | Unscored | Unscored | Unscored |
| 4809615 | Prediction | 19 | 0 | Yes | 0 / 0 / 19 |
| 4903103 | Stock | 5 | 0 | No | 5 / 5 / 5 |
| 4903103 | Prediction | 0 | 0 | No | 0 / 0 / 0 |

All disagreements shown are in payload bits. At 4903103 all three
pre-recovery decisions match the transmitted partial word. Stock
overwrites it. Prediction retains the correct decision. This locates
the existing [603ad correction](agree603ad-results.md) and cannot
be counted as a gain again. On 4809615 the incorrect ending is in
addition to block 0 damage. Keep the endpoint lock.

First and last shared exact controls per origin outside 603bb
(4800007, 4810366, 4900044, 4910367) have zero discrepancies on
both arms. These are paired observations, not eight independent
controls. Comparing to the final word instead would identify both
wrong partial words here. A valid correction could also disagree
with all earlier decisions. This is a diagnostic hypothesis only.

After [603aw setup](early603aw-results.md), require exact counts.

~~~sh
python3 -B "$PYTHONPATH/discord603bc.py" "$PWD/wid0-exports" marker603ak/probe
python3 -B -m unittest test_discord603bc
~~~

## Next check 603bd

For all primary aligned shared endpoints count changed partial
payloads and damage by residual byte count, separating stock and
prediction. Test disagreement with the final word on the remaining
three-byte stock error and first and last exact controls per
architecture at that residual length. Require every corrupt partial
word flagged, no exact flag, all archived arms reproduced. Keep
the four-byte cases as discovery only. Inspect the final overwrite
separately from earlier disagreement and never alter EOM.

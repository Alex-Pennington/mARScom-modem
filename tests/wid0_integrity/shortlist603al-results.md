# 603al · Both search coverage and ranking fail on 4804461

December 29 · Sindri · P0 I20 · Preliminary [frozen check](marker603ak-results.md#next-check-603al).

The [instrument](shortlist603al.py) measures the full 40-bit word
after fixing the trial proposal and decision. An uninstrumented
603af control matched each returned record. Distances are Hamming
errors. Gaps are true word minus comparator, larger is better.

| Seed | Minimum of eight parents | Minimum after union retraining | Fit vs refined / stock | Prediction vs refined / stock |
|---|---:|---:|---|---|
| 4804461 | 15 | 18 | +0.00052828 / −0.00745806 | −0.00196377 / +0.02882476 |
| 4808248 | 10 | 0 | +0.02521584 / +0.00751340 | +0.04504639 / +0.05239410 |

Seven of eight retrained parents on 4808248 are exact. On 4804461
even the closest retraining lies outside radius two. Supplying the
true word retrospectively still loses on fit to stock and prediction
to refined. Reject this shortlist extension. The known word is
diagnostic only. No change to the marker rule or production receiver.

After [603af setup](restrict603af-results.md), require exact counts
and absolute gap tolerance 0.000001.

~~~sh
python3 -B "$PYTHONPATH/shortlist603al.py" "$PWD/wid0-exports" shortlist603al restrict603af/probe
~~~

## Next check 603am

Is the remaining uncertainty confined to the marker? As an optimistic
diagnostic, fix its true location and value and score all 256 possible
final bytes on both seeds. Require the true byte to win uniquely under
both fit and prediction. Compare the strongest rivals and count strict
outrankers. Reject byte identifiability by these scores on either
failure. Never force a marker into receiver output.

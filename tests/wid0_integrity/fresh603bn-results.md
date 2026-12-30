# 603bn · Three exact pairs and no partial repair in eight fresh trials

December 30 · Sindri · P0 I20 · Preliminary [frozen check](strata603bm-results.md#next-check-603bn).
**Stop at the fixed budget.** On both arms 3/8 were exact,
5/8 incomplete and 0/8 wrong deliveries. No gains, losses or
new wrongs. No exact case entered recovery. Neither specificity
on successful repairs nor integrity at scale can be inferred.

The [driver](fresh603bn.py) uses the first four seeds per residual
from 30126300 upward, selected before decoding by the generator
length alone (12 plus floor of 49 times the first uniform draw on
stream 13). Preserve all fields except seed from each corresponding
[603bf](exposed603bf-results.md) case. Draw orders 1 and 2 are
local x86_64 simulation settings. Both arms share each waveform.

| Template / residual | Seed | Bytes | Both outcomes | Recovery calls per arm |
|---|---:|---:|---|---:|
| 4801165 / 3 | 30126302 | 48 | Incomplete | 1 |
| 4801165 / 3 | 30126304 | 58 | Incomplete | 0 |
| 4801165 / 3 | 30126308 | 13 | Exact | 0 |
| 4801165 / 3 | 30126310 | 13 | Incomplete | 0 |
| 4909378 / 4 | 30126307 | 34 | Exact | 0 |
| 4909378 / 4 | 30126320 | 54 | Exact | 0 |
| 4909378 / 4 | 30126330 | 34 | Incomplete | 0 |
| 4909378 / 4 | 30126336 | 44 | Incomplete | 0 |

On 30126302 both change counters were one and only prediction
reported a block veto. Neither arm reached EOM. No inference
about fragment identity from those counters. All exact partial
words had zero refined and training discrepancies. All waveform
digests and normalized records matched the order523 comparison.
No additional ARM request or change to the lock.

After [603bf setup](exposed603bf-results.md) require exact results.

~~~sh
python3 -B "$PYTHONPATH/fresh603bn.py" exposed603bf/probe
~~~

## Next check 603bo

Isolate 30126302 with the existing 603bf observer. Compare the
incomplete prefixes by length and bit distance to the sent prefix,
locate the blocked word and the first divergent decision, if any.
Require baseline parity and no prediction damage to an exact stock
prefix. A blocked change is not proof of harm. Keep successful
partial repair specificity pending disjoint exposed evidence.

# 603ak · The final payload byte and end marker fail differently

December 29 · Sindri · P0 I20 · Preliminary [selected diagnostic](fallback603aj-results.md#next-check-603ak).

The [observer](marker603ak.py) reproduces both archive arms and the
[603ai](prefix603ai-results.md) trial outcomes. In each row all earlier
output words are exact. The last 40-bit block contains eight payload
bits, 32 marker bits and no padding. Each entry is payload / marker
bit errors after accounting for the six-bit cyclic offset. Only the
observer uses the known marker and payload, after decoding.

| Seed · zero-based block | First pass | Refined | Union from first | Union from refined | Stock proposal | Union from proposal | Trial |
|---|---|---|---|---|---|---|---|
| 4804461 · 6 | 3/15 | 4/15 | 4/20 | 6/15 | 0/15 | 2/18 | 4/15 |
| 4808248 · 4 | 4/10 | 2/17 | 2/17 | 0/0 | 0/9 | 0/0 | 0/0 |

The alternate won at symbols 9408 and 6848 respectively (correlations
0.268412 and 0.259021). Both vetoes retain the refined word. On
4804461 the stock payload is exact but its marker is still damaged.
None of the three retraining inputs supplies the correct word. On
4808248 two supply it and the trial ends at bit 168. Reject joint
recovery across the two cases. Neither incomplete bytes nor a
known marker may be substituted for evidence of delivery.

After [scratch setup](truth603q-results.md#reproduction) require exact
counts and correlations within 0.000001 in all three arms.

~~~sh
python3 -B "$PYTHONPATH/marker603ak.py" "$PWD/wid0-exports" marker603ak
~~~

## Next check 603al

Keep both outcomes fixed. Measure distance from the original eight
shortlisted parents and their union retrainings to the complete true
word. Check whether the existing radius of two could reach it.
Separately compare fit and prediction of the true word with refined
and stock. Require reachability and a strict win on both metrics for
both inputs to motivate a shortlist change. Diagnostic scores only.

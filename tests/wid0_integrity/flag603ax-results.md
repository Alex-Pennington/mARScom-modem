# 603ax · Detecting disagreement before a plausible ending

December 29 · Sindri · P0 I20 · Preliminary [paired check](early603aw-results.md#next-check-603ax).

The [observer](flag603ax.py) flags a complete word when either of
two union retrainings differs from the refined decision. It uses no
reference bits in that comparison. The initial slice uses known
lengths of 5k+1 bytes, so this is a diagnostic only. Exclude the
unidentified 4906352. All 17 prediction records matched the archived
outputs excluding costs on local x86_64 with originating draw order.

| Prediction | Flagged / total messages | Flagged block indices, zero based |
|---|---:|---|
| 4809470 wrong | 1/1 | 4 |
| 4800183 incomplete, 4900993 exact | 0/2 | none |
| 4800004 and 4900156 wrong | 2/2 | 0 and 6,8 respectively |
| 4801624 and 4909066 exact | 0/2 | none |
| 4810056 and 4909994 wrong | 2/2 | 9 and 4 respectively |
| 4806978 and 4908212 exact | 0/2 | none |
| Six other missing to exact predictions | 0/6 | none |

The first three anchors pass. On 4809470 the two union decisions
differ by 24 bits. The disjoint pairs use first and last eligible
wrong records per architecture with earlier damage and an exact
match for settings and length, using first and last matching exact
controls respectively. All seven primary missing to exact predictions
in this length class were clean. The only missing to wrong prediction
in that class was the discovery case. Shared wrong deliveries are
a separate challenge. Block 6 on 4900156 was exact despite a 22-bit
disagreement. Block 8 was wrong despite identical retrainings, both
12 bits from refined. Do not use this as a block repair rule.

After [603aw setup](early603aw-results.md), require exact counts.

~~~sh
python3 -B "$PYTHONPATH/flag603ax.py" "$PWD/wid0-exports" marker603ak/probe
python3 -B -m unittest test_flag603ax
~~~

## Next check 603ay

Use all remaining 11 missing to wrong and 25 missing to exact primary
predictions. Use the receiver's EOM bit index to select complete
preceding words. Flag any disagreement using the unchanged rule.
Require every wrong flagged, no exact flagged and no output changes.
Keep all cases even if an error straddles the EOM block. If this
fails, separate unanimous wrong words from damage outside the tested
region. Keep the endpoint lock.

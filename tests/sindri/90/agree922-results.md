# 922 · Both wrong bits were unsettled alongside 24 correct decisions

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/094f051cc9005918a6984edd30de6ab0fc5942f1/SINDRI_STATUS.md)

**Disagreement is ambiguous.** On the short cut 11 of 64 survivors
have bit 659 wrong at release, 15 have bit 661 wrong at its release.
The lowest-cost survivor is among them each time. All 64 agree on
the correct values after step 722, respectively 29 and 27 steps
past commitment. The [best path](stock920-results.md) changed
earlier. Survivor counts are correlated and are not probabilities.

| 8080114 | Wrong emitted | Disagreements at commitment | Correct among disagreements | Latest additional steps |
|---|---:|---:|---:|---:|
| Noise long | 0 | 25 | 25 | 26 |
| Noise short | 2 | 26 | 24 | 29 |
| Intact long | 0 | 0 | 0 | 0 |
| Intact short | 0 | 0 | 0 | 0 |

All four traces cover 1920 payload decisions. No delayed consensus
was wrong on this selected input. Agreement cannot certify truth.
Next challenge on disjoint synthetic traffic and count unanimous
errors separately, with paired intact controls. No change to
traceback or release timing.

## Reproduction

Reuse [914](half914-results.md#reproduction) and [920](stock920-results.md#reproduction)
temporary captures. From modem root run

```sh
python3 -B tests/sindri/90/agree922.py "$CACHE" "$SHORT"
```

Require [driver](agree922.py) exit zero and exact counts. Track one
best history per state, first predecessor on ties. Once histories
agree on a past bit, no extension can change that common value.

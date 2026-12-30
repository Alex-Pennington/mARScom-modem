# 603ah · No-EOM changes can affect the payload or just the tail

December 29 · Sindri · P0 I20 · Preliminary. [Scope](fresh603ag-results.md#next-check-603ah).
On 29123007 stock, original prediction and 603af each returned
35 bytes without EOM. All 27 transmitted payload bytes were exact.
Only the eight subsequent bytes differed. The trial matched the
original veto, with no alternate-loss replacement. The one predictive
event at symbol 8832 declined a union alternative with better prediction
(+0.015863) but worse fit (−0.012863). No exact delivery credit.

## Archived stock versus locked L

Classify missing under the [frozen gate](POOL_ENDPOINT.md) before
inspecting bytes. Count only the common part inside the transmitted
payload. Architecture is that of the sanitized export. This comparison
does not test the 603af trial on the pool.

| Both missing | ARM64 | x86_64 |
|---|---:|---:|
| Primary pairs | 4322 | 4350 |
| Nonempty fragment on either side | 2581 | 2552 |
| Different bytes | 164 | 184 |
| Different length | 0 | 0 |
| Differences within payload | 145 | 164 |
| Newly incorrect bits in at least one position | 101 | 121 |
| More wrong bits overall | 50 | 54 |
| Exact common prefix became incorrect | 2 | 0 |
| Bits repaired / introduced | 1929 / 1008 | 2205 / 1250 |

Of 348 unequal fragments, 39 differed only beyond the payload.
The original unlocked prediction reported EOM in 22 cases per
architecture where L kept stock missing. These are already in
the [lineage analysis](lineage603-results.md) and excluded from
the unequal-fragment counts. No inference about stream or application
exposure. The missing category means no EOM under the frozen rule.

Use [603ag setup](fresh603ag-results.md#reproduction) with verified
exports and the same probe. The [check](fragment603ah.py) reruns
only the changed seed and reads existing records.

```sh
python3 -B "$PYTHONPATH/fragment603ah.py" "$PWD/wid0-exports" restrict603af/probe
```

## Next check 603ai

Identify the two ARM exact-prefix changes. Separate complete payload
from truncated prefix and marker coverage. Compare stock, veto and
603af on just those two inputs using normalized controls. Check how
the research tree handles nonempty no-EOM blocks at the 110D receiver
boundary, distinguishing source behavior from runtime evidence.
Require exact prefix preservation before advancing any trial.

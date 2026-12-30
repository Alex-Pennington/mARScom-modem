# 603be · Eight additional exact outputs pass the partial-word comparison

December 30 · Sindri · P0 I20 · Preliminary [control check](final603bd-results.md#next-check-603be).
[Selection](clean603be.py) requires −3 dB, exact identified primary
pairs with recovery activity on both arms, excluding previous
partial-word controls. Take the first and last remaining seed per
cell. Verify both replayed arms against the normalized archive.

| Origin | Residual bytes | Eligible | First | Last |
|---|---:|---:|---:|---:|
| ARM64 | 3 | 36 | 4800235 | 4810150 |
| ARM64 | 4 | 38 | 4800261 | 4810302 |
| x86_64 | 3 | 43 | 4900242 | 4910297 |
| x86_64 | 4 | 38 | 4900261 | 4909964 |

All 16 replay records matched. Zero discrepancies between final and
each of refinement and two training decisions on the last payload
word, including zero marker-only discrepancies. Recovery ran twice
per arm on 4909964 and once elsewhere. Only 4810150 recorded a
change per arm. Activity anywhere in a message does not establish
activity on its last word. Keep this as a diagnostic. No evidence
for a safe release rule.

After [603aw setup](early603aw-results.md), require exact counts
and all three distance pairs zero on every arm.

~~~sh
python3 -B "$PYTHONPATH/clean603be.py" "$PWD/wid0-exports" marker603ak/probe
~~~

## Next check 603bf

On primary pairs from both origins with both arms exact, residual
three or four and a stock change, exclude prior controls. Count
eligible cases. Trace at most the first and last per cell. Verify a
recovery call on the final payload block explicitly and compare
its incoming and outgoing words. A single correct overwrite flagged
by this check defeats lossless use. Report absent exposure separately.

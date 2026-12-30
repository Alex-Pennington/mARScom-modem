# 603bi · Seven exact controls but no exposure to a last-word repair

December 30 · Sindri · P0 I20 · Preliminary [frozen check](hold603bh-results.md#next-check-603bi).
**Insufficient exposure.** Neither arm flagged any of the seven
remaining −5 dB exact pairs. All 14 normalized records matched the
archive. None entered recovery on the partial word. No inference
about false warnings on successful partial repairs follows.

| Origin | Residual | Seeds in order | Partial block in order |
|---|---:|---|---|
| ARM64 | 4 | 4801808, 4805559 | 2, 8 |
| x86_64 | 3 | 4904586, 4905374 | 8, 10 |
| x86_64 | 4 | 4906826, 4906991, 4908620 | 5, 7, 8 |

No remaining three-byte ARM controls at this level. Both training
results match the payload and marker on every partial word. The
[diagnostic](marker603bi.py) requires marker agreement and payload
disagreement in the same training result. Combining evidence across
different results can produce false flags. No receiver change.

After [603bf setup](exposed603bf-results.md) require exact table
values, no calls on those blocks and all distances zero.

~~~sh
python3 -B "$PYTHONPATH/marker603bi.py" "$PWD/wid0-exports" exposed603bf/probe
python3 -B -m unittest test_marker603bi
~~~

## Next check 603bj

Target actual repairs by selecting previously untested exact pairs
with stock changes in both origins, residual three or four, now
at −3 dB. Prefer the largest ratio of changed blocks to decoded
blocks, tie by ascending seed. Trace at most two per cell. Require
archive parity, at least one verified partial overwrite and no
joint false flag. Report ties and absent coverage. Do not reuse
−5 dB controls or change admission.

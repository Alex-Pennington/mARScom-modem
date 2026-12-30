# 603bl · No final recovery exposure at −1 dB

December 30 · Sindri · P0 I20 · Preliminary [coverage check](remaining603bk-results.md#next-check-603bl).
The [observer](last603bl.py) verified all 32 normalized records.
All 16 pairs were exact and had changes somewhere in the stock
output sequence during recovery. None had a call to recovery
on the final payload block. Both training decisions agreed with
all observed partial words and marker bits. Zero warnings.

| Origin | Residual bytes | Seeds | Partial blocks |
|---|---:|---|---|
| ARM64 | 3 | 4801609, 4802088, 4802241, 4804853, 4809536, 4809870 | 9, 4, 8, 9, 9, 4 |
| ARM64 | 4 | 4801279, 4801749, 4803697, 4807126 | 9, 7, 2, 7 |
| x86_64 | 3 | 4903706, 4904834, 4906127, 4908241, 4908897 | 11, 5, 10, 9, 6 |
| x86_64 | 4 | 4906943 | 8 |

Stop this archive selection. Together with [603bi](marker603bi-results.md),
[603bj](target603bj-results.md) and [603bk](remaining603bk-results.md),
35 disjoint exact control pairs yielded zero partial repairs.
The five earlier exposed repairs in 603bf and 603bh informed the
diagnostic. They cannot be counted as independent support. No veto.

After [603bf setup](exposed603bf-results.md) require exact table
values, no entries on these blocks and zero differences.

~~~sh
python3 -B "$PYTHONPATH/last603bl.py" "$PWD/wid0-exports" exposed603bf/probe
~~~

## Remaining gap 603bm

Keep I20 open pending independent three- or four-byte partial
repairs. Before generating signals, inspect the separately verified
single-path and bridge strata for exact stock changes outside the
primary cases, deduplicating shared seeds. Use archive counts and
the native delay requirement to assess whether exposure is possible.
Report eligibility separately. Only actual final corrections can
test the warning. No repetition of 603bi–bl.

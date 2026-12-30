# 603bf · A final discrepancy would suppress two correct repairs

December 30 · Sindri · P0 I20 · Preliminary [frozen challenge](clean603be-results.md#next-check-603bf).
**Reject any discrepancy with the final word as a veto.** The
[observer](exposed603bf.py) logs actual recovery entry and checks
counts and normalized records against the archive. Select first
and last exact pair with stock change per cell after exclusions.

| Origin / residual | Eligible | Seed | Last payload block | Recovery blocks | Changed block |
|---|---:|---:|---:|---|---:|
| ARM64 / 3 | 12 | 4801165 | 2 | 2 | 2 |
| ARM64 / 3 | 12 | 4810230 | 9 | 5 | 5 |
| ARM64 / 4 | 15 | 4801276 | 8 | 0, 1 | 1 |
| ARM64 / 4 | 15 | 4809792 | 6 | 1 | 1 |
| x86_64 / 3 | 16 | 4900787 | 7 | 1 | 1 |
| x86_64 / 3 | 16 | 4909759 | 5 | 6 | 6 |
| x86_64 / 4 | 8 | 4905377 | 3 | 2 | 2 |
| x86_64 / 4 | 8 | 4909378 | 6 | 6 | 6 |

The arms agree on the listed blocks. All 16 normalized records
match. Only two pairs exercised the last payload block. On 4801165
the incoming refined word had 19 payload and 10 marker bit errors.
On 4909378 it had 13 and 4. Recovery fixed both words completely,
matching both union training decisions on both arms. Neither
discrepancy was marker-only. The other six controls were unexposed.
These eight selected pairs cannot give a population loss rate.
Leave the current endpoint lock and recovery intact.

After [603aw setup](early603aw-results.md) use a new output directory.
Require all assertions and table values exactly.

~~~sh
python3 -B "$PYTHONPATH/exposed603bf.py" "$PWD/wid0-exports" exposed603bf
~~~

## Next check 603bg

Exclude refinement from the warning. Test whether either union
training word differs from the final payload bits on all six
[shared wrong endings](partial603bb-results.md), splitting off the
marker and verifying both normalized arms. Use the two successful
overwrites above and [previous discordant cases](discord603bc-results.md)
as fixed controls without rerunning them. Require every corrupt
ending flagged and no exact flag. Do not apply a delivery veto.

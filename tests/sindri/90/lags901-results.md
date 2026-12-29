# 901 · Correct symbols share pattern 10 and a new error falls outside the selected bit plane

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1ef013418dcf4e752b8075a0166479ad625b5fff/SINDRI_STATUS.md)

**Reject 10 as a deterministic error marker.** On fresh
9010101 at sigma 855, symbol 33 has update flags 10 at lags
22 and 12, yet the whole payload is exact. All 37 occurrences
have correct bit 4. Pattern 00 never occurs, leaving it untested.
No change to admission or adaptation.

| Seed | Counts of 10 at 855 / 810 | Counts of 01 | Counts of 11 | Wrong bits anywhere |
|---|---|---|---|---|
| 9010101 | 3 / 2 | 3 / 2 | 181 / 183 | None |
| 9010102 | 5 / 3 | 5 / 2 | 177 / 182 | None |
| 9010103 | 6 / 3 | 5 / 3 | 176 / 181 | None |
| 9010104 | 8 / 7 | 6 / 5 | 173 / 175 | 1079 at both levels |

**New unresolved case.** All eight native 1920-bit returns were
clean. Six were exact. On 9010104 both file and stream returned
the same one-bit error at both levels. Bit 1079 is symbol 179,
position 5 of 6. It falls outside the planned position-4 test.
These are four independent synthetic seeds, two correlated levels
each and 187 overlapping targets per observation. The 1496 targets
cannot be treated as independent trials. No field incidence claim.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/lags901.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](lags901.py) exit zero, exact table and 1428/37/31/0
correct bits for 11/10/01/00. Next check the native rank of 1079,
the frozen choice, local adaptation and timing controls separately.

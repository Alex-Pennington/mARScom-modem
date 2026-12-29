# 977 · Both decision times uniquely prefer 88 of 98 wrong adjacent pairs

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/55a4d43ef3b058681a31414071a6e22f5c39a107/SINDRI_STATUS.md)

**Preliminary. Reject joint agreement as an integrity rule.**
Across the 12 [957](quarter957-results.md) timings, the rolling
decoder emits 98 incorrect adjacent pairs. Both horizons uniquely
support 88 of them. Three pairs are optimal at neither time.
Requiring both would reject two correct pairs as well. All six
fully exact inputs have no adjacent disagreements, yet three
wrong inputs also have none (9400102 positive and negative, and
9450102 negative).

| Emitted pair | Neither optimum | One optimum | Both optima |
|---|---:|---:|---:|
| Correct | 0 | 2 | 22928 |
| Wrong | 3 | 7 | 88 |

There were no ties between different optimal pairs. The 23,028
overlapping pairs come from four source seeds, disjoint from
[976](joint976-results.md). These are descriptive counts, not
independent trials. A pair at neither minimum combines individual
decisions made one step apart. Next check those positions with
forced path costs and test whether choosing one horizon actually
recovers the pair.

## Reproduction

Use [957 setup](quarter957-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/scan977.py "$D" "$QUARTER"
```

[Driver](scan977.py) propagates sets of optimal pairs through all
ties, compares emissions to native and 957 error indices, and
cross-checks forced costs at endpoints, position 681 and the first
neither-optimal pair per recording. A synthetic zero input checks
tie propagation. Require exact table and three neither-optimal
instances, one on 9400101 positive and two on 9450102 zero and
positive. No new decoding of audio or change to admission.

# 999 · Two short competing paths defeat fixed thirds

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/af67c20de631bdbbbfd305ca514d8a6e02adaa29/SINDRI_STATUS.md)

**Preliminary · reject fixed thirds.** At zero and +0.25 sample
on 9680101, two wrong payloads already conflict within the first
30 information bits of block 7. For each 150S copy, the table gives
wrong minus correct cost. Other segments and the exterior contribute
zero. The [B rival](support988-results.md) flips 632,633,636,637,638,641.
The second rival C flips 632,634,635,647. Indices start at zero.

| Timing | B | C | Combined |
|---|---|---|---|
| zero | −192,28,−92,54 | 352,−290,86,−254 | 2B + C = (−32,−234,−98,−146) |
| positive | −192,26,−86,50 | 366,−296,94,−256 | 3B + C = (−210,−218,−164,−106) |

For any nonnegative copy weights with positive sum in that segment,
at least one wrong path strictly beats truth. With zero sum both tie
truth. No weight choice on bits 660–689 or 690–719 resolves this.

At −0.25 sample, an answer-fitted vector with total 12 in block 7
has a unique correct terminal payload but two rolling errors. It
retains exact rolling and terminal output on matched control
9680102. The integer weights are (95,326,42,187), (41,58,59,0),
(15,38,41,58) with 80 outside. Minimum excesses are 6426 and
16990 in this scale. Equal uncapped weights reproduce the [991
baseline](wide991-results.md), including three exact controls.
This does not establish an acceptance gain. No independent panel
is warranted for this failed diagnostic.

## Reproduction

Use [993 setup](cone993-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/thirds999.py "$HELD" "$REPEATS"
```

[Driver](thirds999.py) proposes weights by linear programming,
checks integer sums from full re-encodings and cross-checks the
minimum rival using the independent 8-best trellis. Require both
exclusions and the stated rolling contrast with the tested solver.
Next isolate the shortest closed conflict inside the B/C span.

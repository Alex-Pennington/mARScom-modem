# 1001 · Three closed conflicts narrow two boundaries to 400 placements

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ba3612588489b1349e89493937b8003cdeab7915/SINDRI_STATUS.md)

**Preliminary.** The same three inclusion-minimal conflicts occur at
zero and +0.25 sample on 9680101. Each row lists a nonnegative
integer combination of rival excess costs. All four entries are
strictly negative. An unchanged nonzero vector on that interval
must therefore prefer some wrong path. All zero gives ties.

| Closed interval | Zero delay | Positive delay | Boundary needed |
|---|---|---|---|
| 632–648 | −964,−76,−84,−6 | −2136,−26,−2,−26 | 633–648 |
| 649–694 | −30,−128,−198,−16 | −142,−42,−704,−236 | 650–694 |
| 669–705 | −36,−170,−58,−70 | −36,−220,−94,−106 | 670–705 |

Two boundaries are necessary. With exactly two, the first must
start a segment at 633–648 and the second must hit both remaining
intervals at 670–694. Only 16 × 25 = 400 of 3916 placements remain.
This establishes no feasible three-segment fit. A rival crossing
a boundary can still beat truth. The negative delay and all three
9680102 controls admit a constant fit inside the full block.
These are terminal cost constraints, with no new deliveries.

## Reproduction

Use [993 prerequisites](cone993-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/block1001.py "$HELD" "$REPEATS"
```

[Driver](block1001.py) advances the end only while an interval
can be fit. A passing interval covers all subintervals. An excluded
one rules out all supersets for a constant vector. For each earliest
failing end retain the latest failing start, then verify that
removing either endpoint admits a positive minimum. The driver
cross-checks the XOR trellis against [1000](span1000-results.md)
on all six inputs and re-encodes each rival. Require exactly these
minimal intervals twice and none elsewhere. Next use shared rival
bounds before any full-path search on the remaining placements.

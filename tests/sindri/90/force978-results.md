# 978 · The earlier pair wins all three split decisions but loses both correct controls

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5c35cc67c6c294037c01540d3f74cc9c0c4909f2/SINDRI_STATUS.md)

**Reject blanket substitution.** In each of the three cases
where the rolling pair minimizes neither cost, the earlier winner
is correct and the later winner is wrong. Both already-correct
one-horizon controls would be corrupted by taking the earlier
winner. Among all ten wrong exceptions the earlier winner is
correct five times and the later four. Neither is correct at
9400101 positive bit 660. These overlapping local comparisons
do not represent changes to whole payloads.

| Seed and shift | First decoder bit | True XOR | Earlier excess costs | Later excess costs |
|---|---:|---:|---|---|
| 9400101 positive | 659 | 1 | 194,0,2,164 | 222,12,0,176 |
| 9450102 zero | 638 | 1 | 170,0,18,110 | 152,16,0,92 |
| 9450102 positive | 638 | 1 | 170,0,16,120 | 154,22,0,104 |
| 9450102 zero | 659 | 0 | 4,0,130,264 | 0,158,248,260 |
| 9450102 positive | 659 | 0 | 4,0,132,266 | 0,158,244,262 |

Columns within each cost vector are XOR masks against the emitted
pair in order 0 unchanged, 1 toggle second, 2 toggle first,
3 toggle both. The last two rows are controls. Only two distinct
source seeds contribute here. Keep the existing protections.

## Reproduction

Reuse [977 inputs](scan977-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/force978.py "$D" "$QUARTER"
```

[Driver](force978.py) checks 12 exceptions, native parity and unique
forced minima against the state masks. Require exact table and
counts. Test the narrower neither-optimal trigger on disjoint seeds
before drawing any inference about which direction is safer.

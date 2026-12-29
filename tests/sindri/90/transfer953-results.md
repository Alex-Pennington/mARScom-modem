# 953 · A direction tie and an incomplete transfer rule out using the smaller set

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d955a1046583ddc5107282ac9366519eea40e0e4/SINDRI_STATUS.md)

**Reject the [952](winner952-results.md) direction rule.** Among
four unequal words, the two strictly smaller completed directions
lead to fewer errors but still deliver wrong bytes. One tie includes
an exact word. The remaining forward replay misses its target after
16 exchanges and cannot be ranked. Every native replay matches the
independent bit history. No changes outside block 7.

| Noisy seed | Transform | Errors base / transformed | Forward rounds / sites | Reverse rounds / sites |
|---|---|---:|---:|---:|
| 9240101 | Delay | 2 / 2 | 0 / 0 | 0 / 0 |
| 9240101 | Clock | 2 / 13 | 11 / 72 | 5 / 53 |
| 9240101 | Joint | 2 / 13 | 6 / 49 | 3 / 44 |
| 9400101 | Clock | 0 / 0 | 0 / 0 | 0 / 0 |
| 9400101 | Joint | 0 / 8 | 1 / 17 | 1 / 17 |
| 9400102 | Clock | 0 / 22 | 16 / 101 incomplete | 2 / 41 |
| 9400102 | Joint | 0 / 0 | 0 / 0 | 0 / 0 |

Forward targets the transformed word. The incomplete replay ends
with 21 errors. Its first exchange already turns an exact starting
word into one with 32 errors. Conversely the first forward exchange
on 9240101 clock yields exact bytes despite two wrong endpoints.
The next exchange loses them. These are correlated synthetic
pairings, no decision rule for selecting that intermediate payload.
Next audit the short-lived recovery and the 16-round miss separately.

## Reproduction

Use the [942 inputs](factor942-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/transfer953.py "$D" "$FACTORS" "$CLOCK" "$FRESH"
```

Require [driver](transfer953.py) exit zero and exact table.

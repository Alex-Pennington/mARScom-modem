# 952 · Changing winners identify small sets that transfer the exact error patterns

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4b821be68b02fcbcea16ca04c113907e5818df0e/SINDRI_STATUS.md)

**Diagnostic only.** At the first differing emitted bit, compare
the winning encoder histories through release. Copy source soft
values only at differing coded positions with unequal values.
Recompute and repeat up to 16 times. The process uses both decoder
inputs and no reference bytes to select coordinates. It cannot
identify the better source. Reference bytes grade replay only.

| Seed | Direction | First bit / copied | Next bit / copied | Total | Bit errors from destination to final |
|---|---|---|---|---:|---|
| 9400101 | Base to delayed outcome | 657 / 23 | 660 / 15 | 38 | 0 → 11 → 12 |
| 9400101 | Delayed to base outcome | 657 / 23 | None | 23 | 12 → 0 |
| 9400102 | Base to delayed outcome | 697 / 9 | 693 / 5 | 14 | 0 → 8 → 6 |
| 9400102 | Delayed to base outcome | 697 / 9 | None | 9 | 6 → 0 |

Each final word matches its source at all 1920 bits. Native replay
matches every intermediate word. All copied coordinates lie in block
7, and the reverse sets are subsets of the forward sets. This
narrows [946](swap946-results.md) from 157 and 136 changes but
does not prove minimality. The second case moves the first mismatch
earlier. Progress means additional copied sites, not decreasing
bit error counts. No EOM or admission change. Test transfer to
unseen pairings before interpreting this asymmetry.

## Reproduction

Use the [942 setup](factor942-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/winner952.py "$D" "$FACTORS"
```

Require [driver](winner952.py) exit zero and exact reported counts and positions.

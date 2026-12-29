# 1014 · Correcting the shortest ambiguous interval still leaves 96 better paths

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/8ccb624128564262275764fe7b31fabed94a0ea2/SINDRI_STATUS.md)

**Preliminary. Reject local correction alone.** On noisy 10030101 the
only shortest interval with at least 32 strictly cheaper closed paths
is 657–677 inclusive in zero-based transmit order. With both boundary
states and all exterior bits fixed to truth, 47 wrong paths beat the
correct path and none tie it. The best cost difference is −386.
All 70 windows of length 21 have zero cheaper paths and no ties on
each of the three controls, including noisy 10030102.

The largest count over the 71 windows of length 20 is 22. Any shorter
closed alternative extends with correct bits at unchanged cost.
Enumeration of all 32,768 possibilities for the 15 free bits followed
by six closing bits reproduces the nonpositive histogram exactly.
Forcing bit 657 alone eliminates 39 of the 47 cheaper paths locally.

## Does that suffice across block 7?

Keep the [1013](closed1013-results.md) true states at 630 and 720.
Now allow other bits inside the block to vary and require only the
listed payload bits to match truth. An input bit constraint does
not fix the state entering that bit. Counts use integer metric excess.

| Correct bits required, inclusive | Strictly cheaper | Truth rank including ties | Best excess |
|---|---:|---:|---:|
| None | 128588 | 128589–131757 | −734 |
| 657 | 49546 | 49547–50785 | −734 |
| 657–659 | 23600 | 23601–24159 | −734 |
| 657–671 | 2537 | 2538–2599 | −650 |
| 657–677 | 96 | 97–101 | −520 |

Both intact controls remain first. Noisy 10030102 retains one cheaper
path at −12 under every nonempty constraint. Knowing all 21 bits
would still exclude truth from a list of 32 on 10030101. These are
conditional counts from two paired synthetic seeds, with no receiver
or live-delivery claim. Keep all existing gates.

## Reproduction

Use the [1003 cache](fresh1003-results.md#reproduction) and run from root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/short1014.py "$FRESH"
```

Require the exact counts above. The [driver](short1014.py) checks
the minimum against an independent nonzero path search for every
21-bit window and verifies restricted counts against enumeration.
Next split the residual competitors at the two edges and distinguish
a wrong incoming state from an independent later error.

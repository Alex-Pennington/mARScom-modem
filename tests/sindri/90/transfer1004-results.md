# 1004 · Fresh controls narrow the shared boundary choices to ten

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/b756ae2f12446da2301d17a3e9808b21f29716d6/SINDRI_STATUS.md)

**Preliminary.** The [1003 failure](fresh1003-results.md) has
different constraints on the two new noisy seeds. On 10030101
no fixed weights inside the middle segment 634–691 can uniquely
favor truth. The first five intervals below fit entirely inside
that segment. On 10030102 the block admits a constant closed-path
fit, even though the frozen weights lose within the middle segment.
Both intact inputs admit constant fits. These are necessary local
checks and do not establish success on open paths.

| 10030101 noisy interval | Frozen boundary inside | Minimum rival excess under frozen weights |
|---|---:|---:|
| 635–661 | none | −9504 |
| 638–672 | none | −8462 |
| 656–673 | none | −8462 |
| 657–675 | none | −20750 |
| 660–680 | none | −9436 |
| 661–700 | 692 | −9556 |
| 668–702 | 692 | 1856 |
| 672–708 | 692 | 4822 |

For 10030102 noise the closed minimum on 634–691 is −14648.
For both intact controls it is +477520. All margins use exterior
80. No new receiver decisions or fresh samples.

## Shared constraints

Intersect these intervals with [1001](block1001-results.md).
The second start must be at least 673 to cut 672–708 and at most
673 to cut 656–673. Then 638–672 needs the first start at 639
or later. Thus only (639 through 648, 673) survive for a shared
three-segment design. These four seeds now inform the diagnosis.

## Reproduction

Use [1003 cache](fresh1003-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/transfer1004.py "$FRESH"
```

[Driver](transfer1004.py) checks the integer bounds and minimal
intervals using the 1001 scan. Require the table, empty conflict
sets on the other three traces and ten shared placements. Next
test one weight vector per surviving pair across all recordings.

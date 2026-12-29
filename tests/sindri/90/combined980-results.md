# 980 · Combining the two costs damages all four already-correct pairs

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ec3663cbac6d5085aac7d0934c026125a4b2135d/SINDRI_STATUS.md)

**Reject.** At each [979](split979-results.md) trigger, sum
excess costs at both horizons and select the minimum among the
original emission, earlier winner and later winner, keeping the
original on ties. All 11 minima are unique. The original pair is
correct four times but never wins. Truth is absent twice. The
other five pairs offer truth once each. Across all 13 inputs the
rule corrects four bits and corrupts seven, increasing wrong bits
from 95 to 98. Seven exact controls stay exact, with no new
whole-payload recovery. This is offline scoring only.

| Input | Already correct at | Truth missing at | Original → rescored errors |
|---|---|---|---|
| 9240101 clock | 662,673 | none | 13 → 17 |
| 9240101 joint | none | none | 13 → 12 |
| 9680101 zero | 668 | 661 | 29 → 30 |
| 9680101 positive | 668 | 665 | 30 → 29 |

At 9680101 positive bit 668 the correct pair has combined excess
534 while the wrong winner has 2. The two horizons reuse nearly
all observations. Summing them gives no independent evidence.
Next compare the matched recording directly to all four possible
pairs with the surrounding emitted bits fixed.

## Reproduction

Use [979 setup](split979-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/combined980.py "$D" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD"
```

[Driver](combined980.py) verifies nonoverlap and prints reference
choice (−1 absent, 0 unchanged, 1 earlier, 2 later), the three
costs and selected choice. Require the table, no ties and no
change on all nine nontriggering inputs.

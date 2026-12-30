# 1119 · Removing 1401 shifts both minima but reverses no decisions

December 30 · Sindri · P0 I22 · Preliminary [two-sided check](cost1118-results.md#next-check-1119).
On 9680101 at 700, erasing 1401 increases the correct path cost
by 90 and the wrong minimum by 74. The correct winner is unchanged.
Neither tied wrong winner survives. Their unique replacement
narrows the wrong-minus-correct gap by 16 across all four bits
and contrasts.

| Additional site omitted | Gap before → after on 655, 659, 660 and 661 |
|---|---|
| None | −30 → −46 |
| 1306 | 68 → 52 |
| 1339 | 54 → 38 |
| 1349 | 74 → 58 |

On 9680102 both minima decrease by 46, with all winning paths
replaced. Multiplicities and gaps remain unchanged. The [observer](erase1119.py)
rechecks each forced cost and intersects complete sets of winning
prefixes. None of the 32 paired gaps changes sign. These are
prefix comparisons at 700, after the studied releases. No change
to receiver timing or production behavior.

After [1033 setup](specificity1033-results.md) require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/erase1119.py "$D/obs1033"
~~~

## Next check 1120

I22, Sindri. Establish whether these later path replacements
change any of the 1920 released positions at lags 34 or 36 or
the terminal winner. Inspect only the new 1401 contrast and
its matched baseline on all eight inputs. If none change, retire
this erasure line while keeping the underlying wrong accepts open.

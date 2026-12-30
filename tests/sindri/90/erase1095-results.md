# 1095 · Removing two observations restores truth on one saved deletion

December 30 · Sindri · P0 I22 Playback · Preliminary [ablation](joint1094-results.md#next-check-1095).
Zeroing the two coded positions 1324 and 1325 leaves joint cost
unchanged and removes the apparent advantage of either competitor
on 9680101 omitting repeat 1. The unrestricted terminal path is
exact there. **Reject the joint winner prediction.** Omitting 0
still leaves all nine errors at the [same positions](older1090-results.md).

| Seed / omitted | Five | Trio | Joint | Minimum | Terminal errors |
|---|---:|---:|---:|---:|---:|
| 9680101 / 1 | 54 | 52 | 106 | 0 | 0 |
| 9680101 / 0 | 414 | 378 | 792 | −68 | 9 |
| 9680101 / full | 458 | 526 | 984 | 0 | 0 |
| 9680102 / 1 | 1398 | 1188 | 2586 | 0 | 0 |
| 9680102 / 0 | 1178 | 1026 | 2204 | 0 | 0 |
| 9680102 / full | 1642 | 1348 | 2990 | 0 | 0 |

[Driver](erase1095.py) uses the 1094 cost convention. Positions
were identified from errors after decoding. This isolates sensitivity
on a known failure. It supplies no blind locator or receiver policy.
After [1033 setup](specificity1033-results.md) require exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/erase1095.py "$D/obs1033"
~~~

## Next check 1096

On the unresolved 9680101 deletion 0, account for the full nine-bit
path difference versus truth by coded site. Is any individual site
necessary for the wrong path to beat truth? For each such site
check the unrestricted winner with that observation alone removed.
Compare against 9680102 and full metrics at those same sites. No
adaptive selection or claim about delivery.

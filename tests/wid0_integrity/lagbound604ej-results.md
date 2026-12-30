# 604ej · A common lag profile cannot recover the reference lead

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject a common nonnegative lag profile on 4803416/6.** Even
the best such profile leaves at least one wrong word ahead by
185.629085 score units. Allowing a different profile for each
tap reverses the result on these same lists. This second result
uses known answers to fit the weights. Block 6 still lacks the
correct proposal.

[Plan](agree604ei-results.md#next-check-604ej) ·
[analysis](lagbound604ej.py) · [tests](test_lagbound604ej.py)

Each entry is the strongest wrong score minus the reference.
Negative values favor the reference. Use the fixed [604eh](training604eh-results.md)
pools and keep the original normalization at symbol boundaries.

| Block | Wrong comparisons | Original | Best common | Best separate |
|---|---:|---:|---:|---:|
| 2 | 8,707 | −476.337653 | −798.205417 | −1959.814452 |
| 6 | 8,210 | 978.579024 | 185.629085 | −200.787064 |
| Both | 16,917 | 978.579024 | 185.629085 | −200.787064 |

Sum the two directed terms for each pair of symbols separated
by k = 1…8. Summing all terms restores every saved score within
1e−9 absolute and 1e−12 relative tolerance. For common weights
sum the two taps before fitting eight nonnegative multipliers
totaling eight. For separate weights fit 16 totaling 16, in
earlier and center tap order per lag. Unit multipliers reproduce
the original score in both cases.

## Why the common profile fails

For any allowed weights, the largest wrong advantage is at least
a weighted average of wrong advantages. On block 6 take wrong rows
2, 9, 37, 119, 304 and 742 (zero-based in saved order) with masses
0.238079, 0.118319, 0.010239, 0.421150, 0.164710 and 0.047503
(shown rounded). At full precision each lag in this average has
advantage at least 23.2036356. Multiplication by eight gives the
bound. The diagnostic independently evaluates this inequality and
the largest gap under feasible weights. They agree within 1e−6.
A different normalization or a different proposal set needs a new
check.

## Reproduce

Use B from [604eh](training604eh-results.md#reproduce) with SciPy
1.17.0. Match counts exactly and bounds within 1e−6. Three tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/lagbound604ej.py" "$B"
(cd "$P" && python3 -B -m unittest test_lagbound604ej)
~~~

## Next check 604ek

Sindri, P0 I01 / R03. Freeze separate multipliers from the joint
fit, rounded as follows. Earlier tap lags 2, 4 and 7 receive
1.56705050, 5.47482095 and 6.29013955. Center lags 1 and 2
receive 1.61077437 and 1.05721463. All other entries are zero.
Check the rounded witness on 604eh. Then rescore cached 604eb
lists from 604eb and 604ec excluding the entire 4803416 signal.
Only use exactly two active offsets in the discovery geometries
(−2, 0) or (−1, 0). Count exclusions. Require every previously
exact leader to remain strictly exact and no new wrong decisions.
Any loss rejects transfer. Keep 32126442 sealed and separate
ranking from missing coverage. No receiver change.

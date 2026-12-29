# 1000 · A 17-bit interval requires a change in repeat weights

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4752bbe9b2b58920588c0fe291a1ed6aa72565ec/SINDRI_STATUS.md)

**Preliminary.** Within bits 632–653, the unique shortest closed
conflict spans **632–648** on 9680101 at zero and +0.25 sample.
Any piecewise constant uncapped linear combiner that makes truth
the unique terminal winner must have a boundary starting at one
of bits 633–648. This is a necessary condition only.

Three rivals suffice. B flips 632,633,636,637,638,641. D flips
632,634,635. E flips 632,634,635,639,642. Each path starts and
ends in the correct encoder state. All contributions outside
the interval cancel. The entries are wrong minus correct costs.

| Delay | Combination | Four copy sums | Minimum gap on 632–647 | Minimum gap on 633–653 |
|---|---|---|---:|---:|
| zero | 15B + 2D + 6E | −964,−76,−84,−6 | 274660 | 2195882 |
| positive | 31B + 4D + 12E | −2136,−26,−2,−26 | 139090 | 896764 |

Strict negativity in every copy guarantees at least one better
wrong path for every nonzero nonnegative mixture. Zero weights tie.
The two right columns use separate answer-fitted integer weights
printed by the driver. Every shorter interval is contained in
one of these two passing intervals. Gaps depend on scale.

At negative delay a fit exists for the full 22-bit span. All three
9680102 controls pass the full span with equal weights, minimum
gaps 314, 332, 246. These are closed paths, two synthetic seeds and
correlated timings. No rolling or EOM performance claim.

## Reproduction

Use [993 prerequisites](cone993-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/span1000.py "$HELD" "$REPEATS"
```

[Driver](span1000.py) enumerates the 65,535 nonzero differences
with six closing zeros, tests shorter intervals by containment,
checks integer sums and re-encodes the witnesses over 1920 bits.
Require the stated shortest interval twice and none on the other
four captures. Next check for disjoint conflicts elsewhere in
block 7 before testing more segment boundaries.

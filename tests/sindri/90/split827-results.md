# 827 · Clipping explains one local preference, probe ordering cannot fix both

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/dfcc098a219cc68a984244b95bcb3a4dfb71c0a8/SINDRI_STATUS.md)

On the centered 8260102 streaming trace, flipping bits 655 and 656
(event A) and flipping 693, 695 and 696 (B) each return to the truth
state after six unchanged bits. The two events change disjoint sets of
ten coded bits. Positive cost favors truth.

| Timing on 8260102 | A native / raw | B native / raw | Cheapest single closed rival native / raw |
|---|---:|---:|---:|
| Early | 789 / 1146 | 970 / 1483 | 69 / 92 |
| Center | −30 / 5 | −50 / −50 | −50 / −50 |
| Late | 758 / 1099 | 978 / 1287 | 252 / 300 |
| Each pure | 1270 / 5080 | 1270 / 5080 | 1270 / 5080 |

Only position 54 on these supports clipped at center, reducing +162
to +127. Removing that clip reverses A's cost alone. This does not
predict rolling decisions after an intervention. All 11 exact controls
had positive minima in both searches, including the other seed.

## Why ordering by trailing error fails even with truth

Order the 34 distinct scored probe errors from lowest to highest on
the centered case. Include tied frames together. Any nonnegative,
nonincreasing set of weights on that order is a sum of prefix indicators
with nonnegative coefficients (successive weight drops, ending at zero).
For every prefix form A + 12B from the uncapped repeat sums. The maximum
is **−21**, so every nonzero such weighting has at least one cheaper
wrong path. All-zero weights give no strict preference.

Each individual signed term on the two supports ranges from −85 to
+162 over the prefixes. With weights at most one, the weighted terms
are convex combinations of prefixes and zero. Lower clipping at −127
cannot occur. Upper clipping at +127 can only lower the margins.
The obstruction therefore covers bounded attenuation with that cap.
It excludes neither separate rounding nor other observables. No file
path inference or change to the receiver.

## Reproduction

After [826](hold826-results.md#reproduction), run the [integer check](split827.py).

```sh
python3 -B "$p/split827.py" "$d/826"
```

Require the exact table, sole changed term and prefix extrema above.
Next score a repeat by agreement of other data in its frame with
their respective three siblings. Exclude all copies of the target bit.

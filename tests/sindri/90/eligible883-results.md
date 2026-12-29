# 883 · The false preference falls outside the frozen comparison

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/99416ea7672e2e92708eb6b730fdc31d2bebdde9/SINDRI_STATUS.md)

**No false flip on this intact control.** The [882](shift882-results.md)
forced comparison at 581 would require reaching rank 476 of 1920.
On 8820101 the native clean output was exact and the frozen
comparison chose the unique minimum at 1109. Its decision retained
the original bytes. Even imposing a nonexistent centered half-depth
dip on both templates left the preference at 1109 correct.

| Bit | Absolute soft value | Scored samples | Flat | Imposed |
|---|---:|---:|---:|---:|
| 581 | 26.471823 | 515 | −78.201 | +56.938 |
| 1109 | 6.676465 | 616 | −36.811 | −29.335 |

Positive favors a wrong change, in millions of squared PCM units.
Compare signs within rows. The imposed fit is diagnostic only.
This is a reuse of one disjoint intact control, with no additional
independent trials. The [772](paired772-results.md) regression
and timing sensitivity still preclude promotion.

## Reproduction

Use the [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/eligible883.py "$B"
```

Require the [driver](eligible883.py) to exit zero, print the ranks
476 and 1, match scores within 0.001 million and report frozen
changed False. Independent QR and NumPy contrasts differed by
less than 0.001 unscaled unit before rounding in all four fits.
Next isolate the four nonclean observations on [7700114](pi876.md)
and check whether the error persists at one rank across conditions.
Keep all nonclean results excluded.

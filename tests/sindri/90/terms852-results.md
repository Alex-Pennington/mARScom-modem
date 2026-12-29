# 852 · The early 150S rival already wins before saturation

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ea09c258a2f5e24385aaa410d690d183ac61e966/SINDRI_STATUS.md)

**Reject repeat-sum saturation as the sole cause.** The fixed
[16-bit rival](accepted849-results.md) costs 177 units less than
truth before limiting the four-repeat sums and 429 less afterward.
Uncapping only block 7 produces a different 13-bit error pattern.
This is a metric diagnostic, without a new acceptance decision.

| Early scaled | Fixed gap before / after | Saturated helpful / harmful | Uncapped errors |
|---|---|---|---:|
| 8370101 stock | 1709 / 1282 | 7 / 0 | 0 |
| 8370101 gain | 2666 / 1862 | 12 / 0 | 0 |
| 8370102 stock | −177 / −429 | 2 / 3 | 13 |
| 8370102 gain | 2205 / 1576 | 6 / 0 | 0 |

On the failing stock arm the four slot sums over the 22 changed
positions were −293, −229, +277 and +68. Three positions had all
four signs wrong. At every positive breakpoint of a common symmetric
cap the fixed gap was negative (−435 to −12). It starts at zero,
is piecewise linear and stops changing above the largest breakpoint.
No single positive cap makes truth beat this path. This extends the
[late exposure finding](repeats822-results.md) to a distinct early
event. Next isolate hard sign changes from magnitude changes between
arms. Unrestricted gain remains rejected. No population claim.

## Reproduction

Use the [849 setup](accepted849-results.md#reproduction). Run

```sh
bash "$p/terms852.sh" "$d/build831"
python3 -B "$p/terms852.py" "$d/build831" "$d/838"
```

The [build](terms852.sh) adds the 685 observer to temporary source.
The [checker](terms852.py) requires native reconstruction of all
180 metrics per arm, the 849 gaps, original PCM, payload and gate
checks. Require the exact table. Only the combining cap is removed
in the diagnostic. Individual observations remain quantized.

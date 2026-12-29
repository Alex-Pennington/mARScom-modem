# 758 · Nonzero minima defeat the zero-floor correction

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e5ddc747084405d529f1e82afab485a687ebd014/SINDRI_BACKLOG.md)

**Reject.** The calibrated [756 score](common756-results.md) had no
correct choice on any of the nine triggered nonzero cases. Seven
additional nonzero dips passed through unchanged. All 16 of these
stock payloads were already clean wrong. There were four exact gains,
no exact losses and no newly wrong deliveries across all 28 pairs.
Nevertheless, the changed wrong outputs introduced 77 bit errors in
positions previously correct. Only 7580104 triggered at .06.
7580102 at .03 placed the estimate 103 samples late.

| Minimum amplitude | Flags / 4 | Stock → selected exact | Clean wrong after | Total wrong bits before → after | Introduced |
|---|---:|---:|---:|---:|---:|
| Full | 0 | 4 → 4 | 0 | 0 → 0 | 0 |
| Quarter level | 0 | 4 → 4 | 0 | 0 → 0 | 0 |
| 0 | 4 | 0 → 4 | 0 | 529 → 0 | 0 |
| .01 | 4 | 0 → 0 | 4 | 533 → 20 | 11 |
| .03 | 4 | 0 → 0 | 4 | 517 → 92 | 50 |
| .06 | 1 | 0 → 0 | 4 | 496 → 387 | 16 |
| .30 | 0 | 0 → 0 | 4 | 399 → 399 | 0 |

File and stream agreed. No ties, missing markers or flag promotions.
These repeated conditions use four fresh draws and a fixed location.
Test the actual positive minimum at known and estimated times before
assigning the errors to timing alone.

## Reproduction

Use [753 prerequisites](flank753-results.md#reproduction), native
Linux x86_64, Python 3.12.16, NumPy 2.3.5 and GCC 14.2.0.
Seeds 7580101–104 use unit transmit level, the 737 noise pairing at
four counts post-fade RMS and a 2400-sample cosine dip centered at
19516. Even seeds use 900 counts RMS pre-fade noise.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/floor758.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" > "$d/floor758"
python3 -B "$p" check "$d/floor758"
```

The [checker](floor758.py) requires all keys. Totals give inputs,
flags, stock exact and clean wrong, truth available, exact, gains,
losses, ties, clean wrong, exact all-clean, stock and final wrong
bits and new bit errors. Require the table above. Keep logs outside Git.

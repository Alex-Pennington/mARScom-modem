# 879 · Removing every other wrong bit clears only one of two false flips

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6e2bc440cb42d71d0dee5c0fd7cb52384ab1c50a/SINDRI_STATUS.md) · [Frozen test](https://github.com/Alex-Pennington/mARScom-modem/blob/e5eee8f8e7ffae34de84862ba9b3db02d556aeb4/SINDRI_STATUS.md)

**Reject surrounding errors as a sufficient explanation.** On
[7720102](paired772-results.md), replacing the other 142 errors
with known truth reverses support for changing correct bit 455.
On [7740103](noise774-results.md), the comparison still prefers
the wrong bit 581 even when the other 71 errors have been removed.
A simultaneous channel fit on common samples preserves both signs.

Positive means the incorrect bit reduces squared error. Stock
context here means the bytes decoded on the fade, reused unchanged
when scoring the intact recording. Truth context differs only at
the other errors. Both native intact controls were clean and exact.

| Seed / bit | Context | Fade pair | Fade common | Intact pair | Intact common |
|---|---|---:|---:|---:|---:|
| 7720102 / 455 | Stock | 17.15 | 17.85 | −220.43 | −218.61 |
| 7720102 / 455 | Truth | −290.89 | −313.31 | −72.89 | −71.99 |
| 7740103 / 581 | Stock | 18.92 | 19.81 | −68.69 | −69.42 |
| 7740103 / 581 | Truth | 16.68 | 17.39 | −71.13 | −71.88 |

Millions of squared PCM units. The original pair fit matches the
pinned QR decision. Common training excludes windows touched by
any of four templates. It uses 38,810 and 39,553 rows respectively,
rank 49. The two fades have different depth and noise order. This
cannot attribute the difference between seeds to either factor.
Known truth is a diagnostic intervention only. No delivery change.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) and NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/context879.py "$B"
```

Require the table within 0.01 million and the assertions in the
[driver](context879.py). Next separate unmodeled amplitude from
additive noise on bit 581 with a noiseless dip, matched intact
input and the known envelope applied to both templates. Check
the sign on the other two 774 false changes. Keep both vetoes.

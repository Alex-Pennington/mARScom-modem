# 881 · A known fade removes four false preferences in corrupted payloads

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/36b30ce24280e30ce24a16120a515ffb1752eb88/SINDRI_STATUS.md)

**Preliminary diagnostic only.** Restoring the actual other errors
did not remove the benefit of knowing the fade. With the received
record and a correct tested bit fixed, modeling the true envelope
on both re-rendered alternatives reversed all four false preferences.
The native wrong payloads remain wrong. This does not amount to a
decoder gain, a usable channel estimate or a release policy.

| Seed / bit | Other errors | Flat dip | Known dip | Flat intact | Known dip model on intact |
|---|---:|---:|---:|---:|---:|
| 7740103 / 581 | 71 | +18.92 | −25.29 | −68.69 | −78.35 |
| 7740102 / 611 | 109 | +29.11 | −20.56 | −84.28 | −76.91 |
| 7740104 / 727 | 103 | +23.83 | −25.82 | −40.77 | −80.83 |
| 7720102 / 455 | 142 | +17.15 | −27.67 | −220.43 | −111.96 |

Millions of squared PCM units, positive favors the wrong flip.
The last row fades the noise too. It is separate from the first
three. The same corrupted context is scored on the paired intact
audio, where native decoders were exact. Common mask sizes for
scoring were 556, 579, 519 and 481. Separate masks gave identical
directions and reproduced the flat QR decisions. Selected errors
only. The [880 truth-context controls](envelope880-results.md)
and [879 contrast](context879-results.md) remain separate.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.
Run the [driver](stock881.py) with assertions enabled.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/stock881.py "$B"
```

Require the printed signs, counts and table within 0.01 million.
Next misplace the assumed fade by ±5 and ±10 ms while retaining
its depth. Any returning false preference rejects robustness over
that range. Keep all integrity vetoes and do not tune to these cases.

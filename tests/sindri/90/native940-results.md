# 940 · Two native wrong accepts leave the correct bytes outside both choices

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a936cf6a3caf537b2a200e1ce99fb38c343df526/SINDRI_STATUS.md)

**Reject two-prefix recovery.** One of two fresh noisy inputs and
the earlier 9240101 case failed. Stock returned success, EOM and 240
bytes on all six inputs. Timing error stayed below 0.042 sample, yet
neither offered path was correct on either wrong accept. A nonzero
margin cannot certify the chosen bytes. Four exact controls stayed
exact in the comparison. No replacement was delivered.

| Seed | Input | Distorted PCM SHA-256 prefix | Stock bit errors | First / second errors | Cost of second minus first |
|---|---|---|---:|---:|---:|
| 9240101 | Intact | 2c7570ff0f44a348 | 0 | 0 / 1 | 156319476843 |
| 9240101 | Noise | 0d1e9a319f644d85 | 13 | 12 / 16 | 8766470734 |
| 9400101 | Intact | e8b5aa73997a10be | 0 | 0 / 1 | 156281677767 |
| 9400101 | Noise | 439808f095197945 | 8 | 8 / 8 | −2885796518 |
| 9400102 | Intact | 89a60c8b5b2ff379 | 0 | 0 / 1 | 156188085150 |
| 9400102 | Noise | 8478ce2899f97845 | 0 | 0 / 6 | 15527110187 |

Unlike [939](slope939-results.md), apply the clock change **before**
conversion to I/Q and regenerate the lists from the actual decoder
input. Cubic spline sampling at (t−5.25)/(1−17.5e−6), round and clip
to signed 16-bit, then use the unmodified 903 playback chain. The
score retains linear interpolation. Each stock stdout matches its
instrumented counterpart, with one decoder capture per input.
All replay bytes match native output. On [924](fresh924-results.md)
the original noisy payload had two errors already. No independent
clock-only attribution, build regression or population estimate.
Next count all cheaper or equal full prefixes before trying a wider list.

## Reproduction

Use [903 setup](play903-results.md#reproduction) through compilation.
Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.

```sh
CLOCK=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/native940.py "$D" "$CLOCK"
```

Require [driver](native940.py) exit zero, six complete observations,
exact hashes and counts, no boundary ties, costs within one unit
and endpoint errors below 0.042. Keep captures outside Git.

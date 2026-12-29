# 1025 · Two Playback repairs, no independent gain

December 29 · Sindri · P0 I22-P · preliminary. The [frozen screen](weight1024-results.md#frozen-1025-playback-screen)
is **inconclusive**. Both selected noisy payloads became exact. All
12 independent signal controls were already exact in stock, including
the four fresh noisy challenges. No eligibility for Pi validation.

| 150S Playback stratum | Pairs | Stock exact | Trial exact | Wrong to exact | Exact lost |
|---|---:|---:|---:|---:|---:|
| Selected noisy 10030101–102 | 2 | 0 | 2 | 2 | 0 |
| Selected intact and 8080114 noisy control | 3 | 3 | 3 | 0 | 0 |
| Fresh intact | 4 | 4 | 4 | 0 | 0 |
| Fresh matched power dip | 4 | 4 | 4 | 0 | 0 |
| Fresh noisy dip | 4 | 4 | 4 | 0 | 0 |

All 17 signal pairs returned 150S, success, EOM, 0.505–16.505 s
and 240 bytes. The two repairs removed 25 and 14 bit errors.
No other bytes changed. Neither receiver returned a message on any
of four fresh Gaussian noise controls. Paired inputs share identical
I/Q. Arms within a seed share a payload. These counts provide no
estimate of a population gain. No Live inference or production edit.

## Reproduce

Follow [903](play903-results.md#reproduction) through the stock builds
using the same pins and environment. Instead of running play903.py use

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/half1025.py "$D"
```

The [driver](half1025.py) patches only a temporary copy. During 150S
Playback, constrained data symbols sent downstream use the feed-forward
output plus half the feedback. Full feedback drives decisions and
adaptation. Replay the frozen seeds and require the table above,
four empty null pairs and `fresh gains [] preliminary False`. Nulls
use the noisy dip RMS and NumPy default_rng(seed + 13000000).
The fresh noisy I/Q SHA-256 prefixes in seed order are 7616b340780088c6,
c29418b829ca4be3, bfffe2bf46539b04 and d721fc892f4b5cd1.

## Next diagnostic 1026

Test endpoint sensitivity separately. Append exactly three seconds
of zeros **after** I/Q conversion on 8080114, 10030101 and 10030102
at sigma 30000, intact and noisy. Compare both builds against the
unpadded results above. Require stock to reproduce the two-bit
[903 failure](play903-results.md), intact exact, matching paired
endpoints and zero lost exact, new or changed wrong payloads. Stop
at first harm. Even six exact trials cannot establish transfer here.

## WID 0 check 604j

On [604i](../../wid0_integrity/cycles604i-results.md) use the same
eight messages, two fading paths, draw order and −3 dB. Change
only the additive Gaussian stream from 1 to 60410. Check each of the
four wrong fixed points for identical erroneous bits under the new
draw, the other three damaged words and 58 originally exact words.
Separate loss of endpoint, recovery calls and missing words. Compare
against an independent replay of the same audio in stock. If any
errors persist, check those messages at +8 dB on the same new stream
to separate noise sensitivity from a persistent channel impairment.
This is a sensitivity test on selected messages, never a delivery rule.

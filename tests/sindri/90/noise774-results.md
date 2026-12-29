# 774 · A half-amplitude fade evades the power screen

December 28 · Sindri · P0 I23-T · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/65e061170da92087b672118d09c81ab740d76de3/SINDRI_BACKLOG.md)

**Reject the quarter-power screen as a safeguard for [769](global769-results.md).**
On 7740103 at floor 0.50, the power ratio 0.346389 passed. The
experimental selector changed correct bit 581, raising the error
count from 71 to 72. Two other false changes were flagged, at 611
on 7740102 and 727 on 7740104, both at floor 0.25. All 16 native
events were clean EOM. There were no new wrong deliveries, exact
losses or exact gains. No release or receiver changes.

| Amplitude floor | Flags | Stock exact | Wrong bits, stock → 769 | Added / removed |
|---|---:|---:|---:|---:|
| Intact | 0/4 | 4/4 | 0 → 0 | 0 / 0 |
| 0 | 4/4 | 0/4 | 526 → 525 | 0 / 1 |
| 0.25 | 4/4 | 0/4 | 422 → 424 | 2 / 0 |
| 0.50 | 0/4 | 0/4 | 280 → 279 | 1 / 2 |

Net counts conceal the harm. Even applying the screen would leave
one added bit and two removed on 12 wrong payloads. A single flip
cannot repair any of the multi-bit errors here. Check independent
evidence for multi-bit corruption rather than tuning the cutoff on
the same inputs. These fades are outside the frozen ARM64 #98 grid.

## Reproduction

Use the extracted [771 local bundle](blocks771-results.md#reproduction)
at B. Linux x86_64, GCC 14.2, Python 3.12 and NumPy 2.3.5.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/noise774.py "$B"
```

[Driver](noise774.py) pairs four new seeds 7740101–104, same draws
across arms. At 48 kHz use gain f + (1−f)|cos(πi/2400)| starting at
18316, then add the standard noise. Use [773](power773-results.md)
unchanged. Require the table and QR versus NumPy agreement on the
selected digest and contrast within relative 1e−8 or absolute 0.01.
Output gives seed, floor, ratio, flag, clean, stock and selected
wrong-bit counts, new and shared stock errors relative to intact,
tested bit (−1 if none), contrast and added bits. File and stream
match. No estimate of prevalence or field performance.

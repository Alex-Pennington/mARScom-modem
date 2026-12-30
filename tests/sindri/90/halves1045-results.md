# 1045 · Two PCM intervals agree even when both options are wrong

December 29 · Sindri · P0 I22 Playback · Preliminary.
[Prior decision](test_exact1044-results.md) · [driver](halves1045.py).
On each seed deduplicate the three rolling outputs (native, +0.25
and −0.25 samples). Render each distinct word on the native grid.
Within the synthetic noise interval [254400,283200) split each pair
after half its squared waveform difference energy. Compare cosine
similarity against the observed PCM separately on each side. Use no
header, timing fit, gain fit or known bits to choose a winner. Require
strict wins on both sides against every other word. A single word
provides no contrast.

| Seed | Errors in offered words | Errors in winner at all three timings |
|---|---|---|
| 9400101 | 0, 12 | 0 |
| 9400102 | 0, 6, 9 | 0 |
| 9450101 | 0 | No contrast |
| 9450102 | 11, 15 | 15 |
| 9680101 | 29, 30, 8 | 8 |
| 9680102 | 0 | No contrast |

The available correct word wins every contested comparison, including
the [9400102 contradiction](penalty1043-results.md). The smallest
winning cosine gap on 9400102 was 0.009635. However, on 9450102 both
intervals prefer four additional errors at every timing, including
the native recording. On 9680101 eight errors remain. Reject as
integrity evidence. Disjoint sample intervals still share selection,
filtering and noise history. The noise location and transmitter are
known, timings are correlated and the truth need not be in the list.
No new receiver run, gain claim or release change.

Use the [957](quarter957-results.md#reproduction) and
[968](held968-results.md#reproduction) scratch builds and caches.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/halves1045.py "$D" "$QUARTER" "$HELD"
```

Require all 18 PCM digest prefixes, archived error checks and the
table above. The printed paired cosine gaps are in millionths.

## Next diagnostic 1046

Add the first three full-prefix paths per timing from 967 to the
rolling choices, deduplicate and repeat the fixed split contrast.
Flag ties at the list boundary. Require unique exact winners on all
timings of 9450102 and 9680101 and preservation of all exact controls.
Count ambiguity separately. Known impairment windows restrict this
to diagnosis even if every comparison passes.

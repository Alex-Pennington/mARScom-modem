# 1050 · One fresh missing word supplied on two independent signals

December 29 · Sindri · P0 I22 Playback · Preliminary. The
[frozen list test](offer1049-results.md#next-check-1050) passed.
The extra option was decisive for one of two fresh noise seeds.
These are six correlated views, with three per signal. Each stock
150S decode had success and EOM with 240 bytes. Five had wrong
payloads. All six observer outputs matched stock and the integer
and rolling reconstructions passed.

| Seed | Stock bit errors 0 / + / − | Options before → after | Exact choices before → after | Unresolved before → after |
|---|---|---|---|---|
| 10500101 | 3 / 0 / 3 | 5 → 5 | 3 → 3 | 0 → 0 |
| 10500102 | 10 / 10 / 5 | 7 → 8 | 0 → 3 | 3 → 0 |

No cutoff ties, lost exact choices or changed wrong choices between
lists. On 10500101 the added option duplicated index 1. On 10500102
the initial list lacked truth and had no strict winner. The added
word at index 7 beat every alternative on both waveform intervals
for every view. Indices start at zero.

This tests list membership and preference on aligned synthetic PCM
from a known transmitter and fixed length. The candidate words use
all three timing observations. There is no independent EOM, null
decision, integrated receiver or Live result. The intact cutoff
ties in [1049](offer1049-results.md) are still unresolved. Preserve
the inconclusive [1028](cross1028-results.md) receiver decision.
Do not count these comparisons as paired deliveries or reopen its
seed panel.

## Reproduction

Follow [903](play903-results.md#reproduction) through the stock builds.
Use a new private directory outside Git. [Driver](fresh1050.py) rebuilds
the 1023 observer in scratch. Append replay for saved traces.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/fresh1050.py "$D" "$D/cache1050"
```

Require exact counts and PCM SHA-256 prefixes in native, +0.25, −0.25
order. For 10500101 these are c5c656351721a95b, 3f5f5b7e36f9aafd,
c2eb73d288fb4dc3. For 10500102 require 614f7457aa535fb9,
60008ba419685cfc, 6e88159c7a229523.

## Next check 1051

On the two saved 1003 native intact controls count all paths at or
below the third terminal cost. Require agreement with the independent
histogram and at most 32 paths per recording. If bounded, include
every boundary tie and both rolling paths. Require a unique exact
strict two-interval winner on both. If over budget or ambiguous,
give no preservation credit. This is an intact list check only.

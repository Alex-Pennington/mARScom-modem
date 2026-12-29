# 1041 · Entire Playback payloads can be stable and wrong

December 29 · Sindri · P0 I22-P · preliminary [1040 test](stable1040-results.md#next-diagnostic-1041).
A payload is stable if every bit retains the same best-path value
from its own emission through the end of the saved trace. Entries
give wrong bits / bits that ever move, in order 0, +0.25, −0.25
input sample. Dashes exclude records already used in 1040.

| Seed | Delay 34 | Delay 68 |
|---|---|---|
| 9400101 | 0/0, 12/9, 0/0 | 0/0, 11/0, 0/0 |
| 9400102 | 0/0, 6/0, 9/0 | 0/0, 6/0, 9/0 |
| 9450101 | 0/0, 0/0, 0/0 | 0/0, 0/0, 0/0 |
| 9450102 | 11/20, 11/20, 15/0 | 13/0, 13/0, 15/0 |
| 9680101 | —, 30/42, 8/9 | —, 34/8, 6/0 |
| 9680102 | —, 0/0, 0/0 | —, 0/0, 0/0 |

Three of eight wrong outputs are stable at native lag and seven of
eight at double lag. All eight exact controls are stable at both.
Reject whole-payload stability as an integrity check. These are six
source seeds with correlated timings. Only lag 34 represents archived
stock emission. No new delivery tests or receiver change.

After [957](quarter957-results.md) and [968](held968-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/whole1041.py "$CACHE957" "$CACHE968"`.
[Driver](whole1041.py) checks stored metrics against rolling and
terminal reconstruction, all 957 error indices and 968 shift counts.
Require exact table. The archived 968 metrics were checked against
native bytes at capture, with no second raw payload copy here.

## Next diagnostic 1042

Strengthen the whole-payload check to unanimity across all 64
survivor states including all tied best prefixes per state, at both
lags on the same traces. Unlike the [924 bit test](fresh924-results.md),
require consensus across every bit for a payload. Reject on one
unanimous wrong payload. Count exact payloads lost to disagreement
and compare tie-aware with single-survivor results.

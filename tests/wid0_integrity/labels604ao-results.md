# 604ao · Correct neighboring labels restore list coverage on two of three omissions

December 30 · Sindri · P0 I01 / R04 · Preliminary [paired diagnostic](rank604an-results.md#next-check-604ao).
**Training errors contribute but cannot explain all three omissions.**
On 29126412 even training on correct neighbors leaves the word outside
width 48. On 29126417 the same substitution moves the correct word
from ranks 13,506 and 5,184 into the first three per state. On
29126416 it slightly worsens the rank of an already represented word.

| Seed / block at −3 dB | Wrong training symbols of 40 | Stock rank before → after | Flat rank before → after |
|---|---:|---:|---:|
| 29126412 / 3 | 19 | 203 → 102 | 188 → 90 |
| 29126415 / 0 | 23 | 3 → 1 | 2 → 1 |
| 29126415 / 4 | 19 | 304 → 1 | 800 → 8 |
| 29126416 / 2 | 25 | 1 → 3 | 1 → 2 |
| 29126417 / 0 | 24 | 13,506 → 1 | 5,184 → 3 |

All five +8 dB counterpart words have zero training errors and rank
one throughout. The [observer](labels604ao.py) verifies first-pass
re-encoding, reproduces each native soft score within 1e−10 absolute
plus 1e−12 relative, matches all 604an ranks and checks waveform
and normalized output parity. Only after decoding does it substitute
the known neighboring symbols offline. It preserves each scored
symbol's exclusion, carrier trajectory, timing, gain window and
selected fingers. The rank is conditional on the correct start
state. Neither that state nor the reference labels are known to the
receiver. No selected recovery, independent Pi grade or delivery gain.

Use [604an setup](rank604an-results.md). Keep the scratch directory
outside Git for subsequent analysis. Require exact tables.

~~~sh
D=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/labels604ao.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_labels604ao)
~~~

## Next check 604ap

On the saved observations, replace the per-symbol finger mask by the
union of fingers active anywhere in the same block. With original
labels first, does this recover all three omissions within 24 without
losing either represented word or any high control? Separately
test the same mask with correct labels to isolate the interaction,
especially 29126412. Require exact native reconstruction. No tuning,
new signal or receiver change.

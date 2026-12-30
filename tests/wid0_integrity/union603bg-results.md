# 603bg · Training disagreement identifies six shared damaged endings

December 30 · Sindri · P0 I20 · Preliminary [diagnostic](exposed603bf-results.md#next-check-603bg).
Flag a difference between either union training result and the
released word in its 32 payload bits only. Exclude the refined
decision. All twelve normalized records matched, with identical
distances on both arms. The [observer](union603bg.py) computes
differences before interpreting them against truth.

| Seed | Output errors | First-trained difference payload / marker | Refined-trained difference payload / marker | Training errors against truth in whole word |
|---|---:|---|---|---|
| 4800463 | 5 | 0 / 0 | 5 / 0 | 5 and 0 |
| 4800542 | 7 | 0 / 0 | 7 / 0 | 7 and 0 |
| 4904523 | 3 | 3 / 0 | 3 / 0 | 0 and 0 |
| 4903891 | 14 | 14 / 0 | 17 / 6 | 0 and 13 |
| 4907151 | 3 | 0 / 0 | 3 / 0 | 3 and 0 |
| 4909872 | 10 | 0 / 0 | 10 / 0 | 10 and 0 |

All six shared errors flagged without relying on the marker.
[603bc](discord603bc-results.md) also flags the two discordant wrong
endings under this comparison. [603bd](final603bd-results.md)
flags the three-byte overwrite. The two exposed correct repairs
from [603bf](exposed603bf-results.md) stay clear. These are selected
cases. Which training choice is exact varies, so neither fixed
choice is a repair. No validated receiver gain or veto.

After [603aw setup](early603aw-results.md) require the table exactly.

~~~sh
python3 -B "$PYTHONPATH/union603bg.py" "$PWD/wid0-exports" marker603ak/probe
~~~

## Next check 603bh

Use disjoint primary exact pairs with residual three or four bytes.
Exclude 603bb–bf controls. Select first and last per origin and
length among the remaining stock changes at the lowest available
SNR per cell. Test both arms with the training-only comparison.
Require no exact flags and all archive matches. Record actual last
word recovery exposure separately. Any exact flag rules out lossless
use. Keep the endpoint protections.

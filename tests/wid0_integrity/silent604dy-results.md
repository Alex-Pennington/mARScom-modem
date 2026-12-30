# 604dy · A second damaged block hides a missed warning

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject the two-disagreement rule.** It detects all four damaged
messages but only four of five damaged words. At 4803416/6 one
union leader agrees with the 26-error stock word. Block 2 triggers
the message warning. Either disagreement detects all five here but
already flagged an exact refinement in [604dx](warning604dx-results.md).

[Plan](warning604dx-results.md#next-check-604dy) · [observer](silent604dy.py)
· [counting test](test_silent604dy.py). On local x86_64 all eight
stock payloads and checked endpoint fields match the archive using
source draw order. No stock recovery calls or marker comparisons.

| Seed / block | First errors | Stock errors | Union A errors | Union B errors | Both differ from stock |
|---|---:|---:|---:|---:|---|
| 4803416 / 2 | 18 | 22 | 15 | 24 | Yes |
| 4803416 / 6 | 19 | 26 | 26 | 22 | No |
| 4800705 / 1 | 14 | 16 | 19 | 0 | Yes |
| 4903733 / 0 | 16 | 17 | 0 | 0 | Yes |
| 4902175 / 2 | 22 | 23 | 16 | 12 | Yes |

Zero flags from either rule on 36 exact words, including all 20
words in the four exact messages 4806642, 4806375, 4909079 and
4901357. The four damaged messages contain 9, 4, 5 and 3 payload
words respectively. No output changed. Selected controls cannot
establish rates, independent ARM attribution or a delivery gate.

## Reproduce

Use X and B with archive604de as in [604dq](reach604dq-results.md#reproduce).
Require this exact roster, counts and per-word errors.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/silent604dy.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_silent604dy)
~~~

## Next check 604dz

Sindri, I01 / R03. Test a warning if either union leader differs
from stock by more than the native two-bit expansion radius. This
is post hoc relative to the two-bit false warning in 604dx. Check
the 34 and 41 saved words separately. Freeze a new −1 dB challenge
using the same 604dy filter and digest order, first per source and
EEE / WWW (4802704, 4801571, 4903364, 4905631). No replacements.
Require every damaged word flagged, no exact flags and perfect
message classification separately. Track common wrong agreement
and partial damage even if the message already has a warning.
No delivery veto or recovery changes.

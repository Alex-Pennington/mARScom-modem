# 604ag · Recovery touches the 1 ms failure but cannot reach truth

December 30 · Sindri · P0 I01 / R04 · Preliminary [paired check](delay604af-results.md#next-check-604ag).
The [observer](closed604ag.py) compares the forward first pass
and a closed path on identical original soft values. Neither
feeds an extra decision into the receiver. It also checks the native
recovery list and selected word. Errors are payload bits per block.

| Seed · −3 dB | Block | Native first | Closed first | Refined stock / flat | Final both | Nearest visited |
|---|---:|---:|---:|---|---:|---:|
| 4804272 at 1 ms | 0 | 20 | 20 | 27 / 27 | 15 | 4 |
| 29126412 | 3 | 18 | 18 | 19 / 19 | 24 | 9 |
| 29126415 | 0 | 24 | 14 | 24 / 16 | 23 | 5 |
| 29126415 | 4 | 25 | 25 | 20 / 18 | 27 | 9 |
| 29126416 | 2 | 24 | 22 | 28 / 20 | 16 | 9 |
| 29126417 | 0 | 23 | 22 | 18 / 14 | 21 | 7 |
| 29126417 | 5 | 3 | 4 | 0 / 0 | 0 | No list |

At 1 ms recovery entered on block 0 with measured delay +17.
The closest of 1,537 initial entries was four bits away. The closest
top-eight parent was 13 away, so expansion could not beat four.
Recovery removed 12 net errors from refinement but still delivered
15 errors at the correct 272-bit endpoint. This variant is separate
from the original 0.5 ms control, where the delay gate prevented
entry. Neither result adds a new cluster observation.

Reject direct replacement by a closed first path as a sufficient
repair. It produces no exact answer on the six bad blocks. It
worsens the first estimate for the last payload byte of 29126417,
later recovered. All other payload words were exact at each stage.
All five matched +8 dB controls were exact at every observed payload
stage. Both builds matched on waveform bytes and normalized records
for each of ten signals. No end-marker or receiver change.

Use [604ad setup](shared604ad-results.md). Require exact integer
results. The printed control2 here has delay changed to 1 ms and
the explicit SNR column overrides the low label on matched controls.

~~~sh
python3 -B tests/wid0_integrity/closed604ag.py "$D"
~~~

## Next check 604ah

For these six bad blocks only, inspect the native coherent soft
values immediately before the fallback to original observations.
Enumerate the existing 24 closed paths per start state separately
on stock and flat evidence. Measure membership and minimum payload
distance to truth without feeding truth into selection. Compare
with 604ae and the 1 ms case here. Include the corresponding +8 dB
words as exact controls. Require parity, all control truths present
and at least one previously unreachable truth before testing any
scoring change. Keep this distinct from [475](refined475-results.md)
and [479](union479-results.md) on other inputs.

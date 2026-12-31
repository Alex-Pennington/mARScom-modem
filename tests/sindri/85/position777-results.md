# Split EOM markers and continuation checks

December 31 · Sindri · I25 / R19 · preliminary integration evidence.
[First plan](https://github.com/Alex-Pennington/mARScom-modem/blob/dd25fe704b5b578bc9037043fa3666af70cba3c5/tests/sindri/85/position777-plan.md)
and [paired controls frozen before opening](https://github.com/Alex-Pennington/mARScom-modem/blob/66cb9e94d2457bd374f485d2b7086bdb99699202/tests/sindri/85/position777-plan.md).

**Reject the first-bit rule for an added-report guard.** Locate the
block containing the last bit of the 32-bit EOM before checking the
next two probes. Keep the first stock report and every other stock
decision intact. The observation did not change delivery.

| Fresh input | Inputs | First bit flags | Last bit flags | Clean exact followers |
|---|---:|---:|---:|---:|
| Cycle 1 valid, split | 6 | 6 false | 0 | 6 |
| Cycle 1 valid, unsplit | 4 | 0 | 0 | 4 |
| Cycle 2 valid, split | 6 | 6 false | 0 | 6 |
| Cycle 2 valid, unsplit | 4 | 0 | 0 | 4 |
| Cycle 2 longer twins, split | 6 | 6 correct | 6 correct | 6 |
| Cycle 2 longer twins, unsplit | 4 | 4 correct | 4 correct | 4 |

Each row uses one stock decode per input. Both positions see the same
decoded frames. The [native search](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110b-appc/src/appc_rx.cpp#L451)
returns the first matching bit, while checking fill through the block
of the last bit. At 3200S a block carries 3,456 bits. For 429–431
payload bytes, the four marker bytes span two blocks. Using the first
bit sees two real probes *inside* the message. At 428 bytes the marker
ends exactly at the boundary. At 432 bytes it begins in block two.

For zero-based EOM bit index e and block width w, use
`1 + (e + 31) / w` with integer division to count complete blocks
through the marker. Retain the frame-count bounds check. Here, where
there was physical continuation, both probe fits exceeded 0.99 and
sync was below 0.10. At true ends, follower sync exceeded 0.99.
Unchanged decision thresholds were 0.55 inclusive on both probes
and strictly below 0.30 on sync.

**Truth and limitations.** Each longer twin matched all transmitted
symbols of the shorter first message through the complete terminal
block. It then carried another 40 bytes and its own EOM. The original
receiver returned a clean prefix in 10/10 such inputs, exact first
messages in 20/20 true-end inputs and exact followers in 30/30.
This is the [known application ambiguity](framing618-results.md).
The marker has legitimate first-EOM semantics. A positive flag
only signals physical continuation. Do not reinterpret stock payloads.
Whole-message first reports include an exact bit and byte check,
mode, EOM and clean status. Diagnostic flags prevented zero delivered
wrongs, recovered zero messages and changed no releases. No sensitivity
estimate, promotion, production change or ARM candidate. The 49
protected recoveries were untouched.

On Linux x86_64 the instrumented receiver used 1.283 s CPU over ten
inputs then 2.591 s over twenty. Peak process RSS was 9,344 then
9,472 KiB. Includes observations and logging, excludes generation
from CPU. No incremental cost estimate. Only ten independent seed
pairs in cycle 2, selected lengths, clean loopback and one mode.
No estimate of the operational false veto rate. Neither the merge
nor fading, longer gaps, decoys or other interleavers were tested.

**Stop after cycle 2.** Retire the first-bit calculation. Reopen with
a pinned integration that applies the corrected check to proposed
additions only. Require intact stock order, first identity, capacity,
no duplicate or added cut, all protected cases and retained valid
additions under independent interference and decoy controls.

## Reproduce

Use a fresh checkout of this research commit with Git, Python 3.12
and g++ 14 (tested 3.12.16 and 14.2.0). The source archive is from
the separate receiver revision. All twenty source blobs are checked.
Use a temporary directory outside Git.

~~~sh
git fetch origin main
D=$(mktemp -d)
git archive 7277795f3b98a300d80f2be224141048cc38aed0 third_party/m110b-appc/src | tar -x -C "$D"
cd tests/sindri/85
python3 -B -m unittest discover -v
python3 -B position777.py "$D/third_party/m110b-appc/src" "$D/observer"
~~~

[Fixture](position777.cpp) · [observer](position777.inc) ·
[scorer and build](position777.py) · [negative tests](test_position777.py).
The program requires complete observations. Expect 20 exact reports
and six first-bit vetoes in cycle 1. In cycle 2 expect ten clean
prefixes, ten exact first reports, twenty exact followers, six first-bit
false flags and no missed continuations. Expect zero last-bit errors
in both cycles. CPU and RSS vary. Keep native output private.

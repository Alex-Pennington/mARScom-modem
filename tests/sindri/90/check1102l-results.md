# 1102l · Independent playback checks after the block and tail correction

**December 31 · Sindri · I26 / I27.** The [merged checker](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480)
rejected all four previously accepted marked claims. The fixed
timing comparison retained all ten complete correct claims. It
also stopped giving full credit to eight correct clipped claims.
Keep that cost visible. This verifies specific checker behavior.
The receiver never ran and no decoder or live improvement follows.

## Paired evidence

| Supplied inputs | Earlier wrong called real | Merged wrong called real | Merged correct called real |
|---|---:|---:|---:|
| [150S and 300S, original probes](marked1102k-results.md) | 4/4 | 0/4 | 4/4 |
| Same messages, previous D2 probes restored | 0/4 | 0/4 | 4/4 |
| [600S and 600L, aligned final bit](cancel1102d-results.md) | 1/2 in symbol model | 0/2 | 2/2 |
| [600S, clipped width controls](printed1102j-results.md) | 4/8 | 0/8 | 0/8 |

The earlier columns use recorded evidence. The unmarked 600L error
passed an idealized count check in 1102d. Its new observation uses
samples through the merged checker, so this row is not a direct
before/after estimate. No incidence rate or independent draws assumed.

[Marked checks](check1102l.py) use 1102k's transmitter, payloads and
changes. All eight altered claims got zero bytes. Correct claims
retained all 1,848, 2,244, 3,520 or 4,312 bytes. Each report covered
the physical blocks including the tail. [Controls](controls1102l.py)
use the [600 bps encoder](symbols1102l.cpp). For five full blocks,
the emitted waveform lacks EOM and the reference includes it.
Their data symbols agree up to the flush on the true claims.
The final-bit check rejected both altered endings with zero credit.
The true claims retained all 225 and 1,800 bytes.

For clips, preserve 1102j's unmarked reference, D2 control and
cutoff. Correct full credits fell from 8/8 to 0/8. Both true and
altered claims now abstain with 1,079, 1,124, 1,394 or 1,439 verified
bytes for 25, 26, 32 or 33 blocks. All 16 withheld the incomplete
45-byte block plus the preceding byte. No credit reached the altered
byte. This says nothing about earlier errors in the preceding block.

The strict and non-strict parser decisions agreed on all 36 claims.
None promoted a failed receiver. Timing, message bytes, receiver
status and carrier alignment are supplied. The equalizer, observation
counts, window decisions, last-bit calculation and parser run from
the merge. A supplied correct control on incomplete audio can lose
full credit without any loss of a decoded message. These tests do
not cover fading losses, recordings, RF, sensitivity or CPU.

## Reproduction

Linux x86_64, GCC 14.2, Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.
In the research checkout with the merge available locally, run

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=72a898d52a8a1a57498c37c11ad4fbe145e53480
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102k.cpp" -o "$d/marked"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102l.cpp" -o "$d/control"
python3 -B "$p/check1102l.py" "$d" "$d/marked" > "$d/marked.log"
python3 -B "$p/controls1102l.py" "$d" "$d/control" > "$d/width.log"
python3 -B "$p/verify1102l.py" "$d/marked.log" "$d/width.log"
(cd "$p" && python3 -B -m unittest test_check1102l)
~~~

Expect [36 unique decisions](verify1102l.py) and [three tests](test_check1102l.py).
Used a sparse copy with Git blob checks at the indicated revisions.
No full receiver suite or clean-clone reproduction claim.

## Decision

Close the tested I26 and I27 fixtures at this pin. Retain the
[reported fading boundary](https://github.com/Alex-Pennington/mARScom-modem/pull/103)
and live evidence gaps. [I07](https://github.com/Alex-Pennington/mARScom-modem/issues/100)
remains P0. Next test whether the preceding block can receive credit
for an altered byte 6–25 bits before the boundary at 600L, with
fully supported and clipped exact controls. Require no unsupported
prefix or false real and no loss on supported exacts. No new receiver
candidate or production edit.

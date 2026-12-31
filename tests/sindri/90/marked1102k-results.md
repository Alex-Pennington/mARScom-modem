# 1102k · Marked 150S and 300S claims can pass despite counted errors

December 30 · Sindri · preliminary · P0 I26 · [#96](https://github.com/Alex-Pennington/mARScom-modem/issues/96)

**Four supplied wrong claims received full credit on clean, complete
EOM-marked data sections.** All four were rejected after changing
only the previous D2 group in the received probes. All eight exact
controls passed. The changed bits were inside a partly examined
block. No extra clipping was applied. These are selected playback
fixtures with a supplied decoder flag. They establish neither a
natural wrong decode nor an incidence rate.

[Plan](printed1102j-results.md#next-check-1102k) ·
[search and trials](marked1102k.py) · [encoder](symbols1102k.cpp)
· [comparison](printed1102j.py) · [tests](test_marked1102k.py)

## What changed

With D2 present the checker counted one far data mismatch on the
last printed line. It skipped the other hard discrepancies in the
first frame of the partial physical block, as predicted by
[1102i](edge1102i-results.md). Returning only the preceding D2
probes to scrambler phase restored the counts. No far probe was
counted. Every earlier line had zero hard data mismatches.

| Mode | Bytes credited for wrong claim, original / control | Printed lines | Physical blocks incl. EOM | Last physical block examined, zero-based | Hard mismatch frames counted | Far counts, original / control |
|---|---|---:|---:|---:|---|---|
| 150S | 1848 / 0 | 168 | 167 | 163 | 0, 0, 1 | 1 / 3 |
| 150S | 2244 / 0 | 204 | 202 | 198 | 0, 0, 1 | 1 / 3 |
| 300S | 3520 / 0 | 160 | 158 | 155 | 0, 1 | 1 / 2 |
| 300S | 4312 / 0 | 196 | 193 | 190 | 0, 1 | 1 / 2 |

Both parser policies agreed. Failed flags produced no decode.
The complete symbol stream includes the marker, flush and padding.
The [checker](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L693-L735)
reserves one frame. Dividing the remainder by the printed line
count gives width 35 even though the physical block width is 36.
The last printed line ends 12 frames into a physical block at
150S and 20 at 300S. Its final two frames are excluded. Another
131 and 87 available frames respectively fall outside the lines.
The tail report counts the data as covered. The discrepancy here is
inside the counted span, distinct from a completely unseen suffix.

## Why these patterns

The [1102e](phase1102e-results.md) two-discrepancy boundaries are
unchanged. Even when omitting frame zero, the minimum cost over
nonempty changes is two at reaches 15 and 21 respectively. Larger
reaches within the same block only add counted positions. The
earlier below-boundary witnesses still cost at most one.

Search downward from each boundary with the actual interleaver.
Start each error event from zero encoder difference and leave the
terminal state free because carry into the following block is
outside these lines. Track the total mismatch count capped at two
and the count outside frame zero capped by rejecting paths above
one. Include repeated symbols separately. Retain the fewest changed
bits at each state, breaking ties by earliest positions. Require
at least two total discrepancies and at most one outside frame zero.

* 150S has no such contrast at reaches 14 or 13. At 12, change
  bits 69, 71, 73, 77, 78, 79, 82, 88 and 89.
* 300S reaches the contrast at 20. Change bits 178 and 179.

Bits start at zero in the indicated partial block, least significant
bit first within a byte. Use L = 36m − reach for m = 5 and 6 and
`default_rng(11022000+L).bytes(L*block_bytes)`. Check every
location against the full C++ encoding, then both measured sample
comparisons against the prediction.

## Reproduction

Use the [1102d build](cancel1102d-results.md#reproduction) through
compiling its permutation probe on 8f76186bf731eff936adc95262620fe333a9a300.
Keep the same directory d and path p. Run from the research root.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102k.cpp" -o "$d/marked"
python3 -B "$p/marked1102k.py" "$d" "$d/probe" "$d/marked"
(cd "$p" && python3 -B -m unittest test_marked1102k test_printed1102j test_edge1102i test_samples1102h test_width1102g test_carry1102f test_phase1102e test_cancel1102d test_edge1102c test_scope1102b test_scope1102a)
~~~

Expect [8, 4, 0] for exact passes and wrong passes with original
and restored probes, and 33 tests. The [1102j controls](printed1102j-results.md)
use the same fixed timing, filter chain and parser. These marked
fixtures include no preamble search, carrier acquisition, receiver
or WAV round trip. No live delivery, proposed transmitter change or
ARM candidate. Keep the existing finding open.

## Next check 1102l

Sindri · P0 I26 and I27 · independent validation.
[Issue 96](https://github.com/Alex-Pennington/mARScom-modem/issues/96#issuecomment-8244317459)
and [issue 97](https://github.com/Alex-Pennington/mARScom-modem/issues/97#issuecomment-8244317661)
have implementation work underway. Await a pinned change before
checking the four marked pairs, width controls and the separate
aligned absent-EOM final bit against it. Require zero unsupported
credits, no false promotion and no loss of supported exact controls.
Track abstention separately. Do not infer natural receiver exposure
from supplied claims or duplicate implementation work.

# 604fg · Wrong-word transfer depends on the joint tracking state

December 30 · Sindri · P0 I01 / R03 and R05 · preliminary diagnostic

[Scope](transfer604ff-results.md#next-check-604fg) · [Probe](state604fg.py)
· [Input pairs](masks604fe-results.md)

**On 4905845, only the joint exchange of timing, carrier and fingers
reproduces the donor's first and final decisions both ways.** None
of the eight configurations yields an exact word. On 4805682 the
complete exchange preserves exact delivery. A partial exchange
creates a 25-bit wrong payload at the correct 296-bit end.

## Word 2 tracking

Hold receiver input and preamble acquisition fixed per recipient.
As in [604fc](exchange604fc-results.md), A and A+B share the
prefix and the extended suffix. At word 2 entry copy residual
timing (T), carrier increment and tracked complex gain (C), or
side-finger gains and powers (F). This occurs inside the symbol
loop. Earlier cached recovery timing and receiver history stay
native. Check all 49 scalars, exact self reload, unchanged flat
control and earlier words. Full transfer matches the donor trace
from word 2 onward including the endpoint. Later decisions match
self for every subset.

Distances are bits to the opposite first / final word. The last
two columns are final errors against truth on the exact control.

| Donor fields | 4905845 A | 4905845 A+B | 4805682 A | 4805682 A+B |
|---|---:|---:|---:|---:|
| Self | 26 / 26 | 26 / 26 | 0 | 0 |
| T | 15 / 16 | 16 / 21 | 0 | 0 |
| C | 25 / 18 | 17 / 14 | 0 | 0 |
| T+C | 15 / 17 | 16 / 19 | 0 | 25 |
| F | 16 / 23 | 21 / 15 | 25 | 0 |
| T+F | 17 / 24 | 17 / 18 | 0 | 0 |
| C+F | 18 / 29 | 21 / 18 | 0 | 0 |
| T+C+F | 0 / 0 | 0 / 0 | 0 | 0 |

F into A and T+C into A+B represent the same mixed state.
Count this as one failure. Quality 0.273311 cleared the weak
gate. All three word decisions have 25 errors. On 4905845 the
eight mixtures give 18–26 final errors at the correct 304-bit end.
Reject partial state substitution. Keep both cases as controls.

## Missing 4805360 · clock versus frequency

Compare original input and quiet A. Exchange the fitted sampling
rate and effective frequency after acquisition. Anchor the sample
position at payload start including phase offset. Rotate the
tracked gain for the frequency change at that anchor. Verify
unchanged input, flat control, acquisition origin, sample position
within 1e−9 sample, and exact self replay. The frequency intervention
includes the phase adjustment. It does not redo acquisition.

| Fitted rate used | Histories × frequency settings | Word 9 quality | First → final errors | Outcome |
|---|---:|---:|---:|---|
| Original +68.614 ppm | 2 × 2 | 0.287239–0.287240 | 15 → 0 | exact 424 bits |
| Quiet +138.224 ppm | 2 × 2 | 0.239278 | 19 → 18 | 360 correct bits, no EOM |

The rate exchange flips the outcome both ways. Changing only
frequency does not. This isolates one short synthetic case. Access
to the other history is diagnostic only. No gain estimate or
operational rule follows. Keep weak disagreement protection.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
From tests/wid0_integrity run the following. Require discrete
results exactly and quality within 0.000001.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B state604fg.py
python3 -B -m unittest test_transfer604ff test_masks604fe test_exchange604fc
~~~

## Next check 604fh

Sindri · P0 I01 / R03. Separate complex gains from stored powers
in the 4805682 mixed state and in the complete 4905845 transfer.
Compare unchanged inputs and native self traces. Require reciprocal
reproduction of first and final words and endpoint before calling
either field sufficient. Keep 4902120 as a disjoint exact control.
For R05, test whether the fitted rate changes word 9 through
accumulated timing drift or earlier tracking by anchoring the
same slope exchange at word 9. Preserve all release gates.

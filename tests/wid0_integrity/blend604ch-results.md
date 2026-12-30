# 604ch · No fixed blend repairs the discovery without paired damage

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary, two selected signals

**Reject the entire fixed mixture for this paired requirement.**
The [604cg control](dynamic604cg-results.md#next-check-604ch) worsens
from 21 to 26 wrong bits at every weight that could recover the
discovery word. This includes all possible choices of the eight
expansion parents under the stated scoring rule. The underlying
wrong deliveries remain open.

## Necessary weights

Let α be the fraction of the [overlapping-pair score](pooling604cf-results.md)
and 1−α the original fraction. Blend normalized scores at each timing
offset before maximizing. Hold the decoder, pre-recovery inputs, initial
word proposals and expansion radius fixed as in 604cg. For a particular
target offset, its line must be at least as high as every rival line
at every rival offset. [Intersect those linear inequalities](blend604ch.py)
on [0,1] and take the union over target offsets. Allowing ties gives
the proposed blend every chance. These are continuous bounds, with
floating-point arithmetic.

| Signal and required word | Surviving offset | Initial 1,537 | Original 8,095 distinct visits |
|---|---:|---:|---:|
| 30126424 block 8, exact | 0 | [0.856972769, 1] | [0.856972769, 1] |
| 29126417 block 0, original winner | +1 | [0, 0.714265403] | [0, 0.714265403] |

The ranges already miss by 0.142707366 before expansion. A different
winner could in principle still limit the control to 21 errors or
fewer. The following check excludes that possibility here.

## Dynamic search on the control

[Expanded diagnostic](parents604ch.py) enlarges the interval to
[0.85697, 1]. In a temporary observer, collect every one- and two-bit
edit of the first 32 parents at α = 1. The observer checks the exact
visit sequence, distinct initial words and score agreement within 1e−12.
This larger list is a superset for analysis only.

1. For each of 64 equal subintervals, bound each included parent's
   best score below by the maximum over offsets of the smaller endpoint
   value at that offset. Bound every excluded parent's score above by
   the largest endpoint value across all excluded lines. Linearity
   makes both bounds valid throughout each subinterval. The eighth
   included lower bound exceeds the excluded upper bound by at least
   0.0030826817. All possible top-eight choices therefore lie in the 32.
2. Across 27,666 distinct words, the initial 26-error winner's +1 line
   beats every other word's lines by at least 0.0006722484 at the lower
   endpoint and 0.0013460298 at the upper endpoint. Each difference
   is linear. That same initial word wins every permitted expansion
   throughout the interval. Both arms give the same result.

The discovery may lose additional weights to newly searched rivals.
That can only shrink its feasible range. The conclusion is conditional
on these observed proposal sets. It does not cover decisions that
change earlier blocks and thereby alter the input, alternative gain
models, or weight selection that varies by signal. No thresholds were
chosen for delivery. No new held-out signals, production changes,
submission or breakthrough claim.

## Reproduce

Use the [604cg setup and scratch directory](dynamic604cg-results.md#reproduce)
with the 604cf observer executable still present. In a fresh checkout
only the 604ab baseline and 604cf observer need building for this step.
Expect both shared intervals empty, the table above and the dynamic
bounds within 1e−8. Require the stated counts and positive gaps.

~~~sh
P=tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
python3 -B "$P/blend604ch.py" "$D"
python3 -B "$P/parents604ch.py" "$D"
(cd "$P" && python3 -B -m unittest test_blend604ch test_dynamic604cg test_pooling604cf test_interval604ce)
~~~

## Next check 604ci

Sindri, I01 / R03. Test whether independent prediction of the next
interval separates the discovery from the coverage failure. Estimate
the two complex gains on interval k and evaluate them without refitting
on k+1, then reverse direction. Average the two normalized directional
scores at each offset before maximizing. Use only the 25 adjacent pairs,
no tuning. First validate the residual calculation against direct complex
least squares on disjoint synthetic samples. On the native frozen visits
require exact 30126424 blocks 3, 4 and 8, and no increase over 21 errors
on 29126417 block 0. Keep the two directions and their winners separate
in the report. If either signal fails, measure whether truth is outranked
even when explicitly inserted on 29126417 before changing the proposal
generator. Any pass still needs dynamic search and new disjoint controls.

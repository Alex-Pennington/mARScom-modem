# 604ff · Selection-only transfer corrupts an exact control

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic

[Plan](masks604fe-results.md#next-check-604ff) · [Probe](transfer604ff.py)
· [Parser test](test_transfer604ff.py)

**Reject generalizing the selection transfer.** On 4805682 both
native histories are exact at 296 bits. Substituting the other
history's energy and rescoring sets in word 2 creates 16 payload
errors in A and 3 in A+B. Both trials still reach the correct EOM.
The same happens copying all three uses. These forced trials use
a second recording as a donor. Neither stock nor a proposed receiver
implements the substitution.

## Reciprocal comparison

These are the disjoint signals in 604fe. The donor is the opposite
history of the same seed. The two numbers are distances to its
first and final word. Parentheses give final payload errors in
word 2 against truth when released.

| Seed and recipient | Self | Energy + rescoring | All three uses |
|---|---:|---:|---:|
| 4905845 A | 26 / 26 (18) | 16 / 24 (24) | 16 / 24 (24) |
| 4905845 A+B | 26 / 26 (20) | 0 / 29 (25) | 0 / 29 withheld |
| 4805682 A | 24 / 0 (0) | 0 / 16 (16) | 0 / 16 (16) |
| 4805682 A+B | 24 / 0 (0) | 24 / 3 (3) | 24 / 3 (3) |
| 4902120 both | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |

Energy alone suffices for the 16 errors in A. Rescoring selection
alone suffices for the 3 errors in A+B. Other final words in
completed trials match self. EOM stays at 304, 296 and 352 bits
respectively except in the withheld trial, which stops after
two blocks. Self reloads reproduce native traces. Matching prefix,
extended suffix, acquisition, preceding blocks and flat control
checked. Counts use wire-order decisions and the trial release
boundary. Two directions on one seed are dependent.

## Separate missing control · R05

On 4805360 the unmodified −5 dB baseline delivers 424 exact bits.
Word 9 quality 0.287239 allows rescoring to repair 15 errors.
Both quiet histories stop after 360 correct bits. Word 9 quality
0.239278 falls below 0.25 and the two passes disagree with 19 and
18 errors respectively. Preserve the stop. The fitted rate changes
from +68.614 to +138.224 ppm and frequency from 74.2695 to 74.6491 Hz
between the baseline and both quiet histories. The cause of this
loss across inputs remains open.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
From tests/wid0_integrity run the following. Compare discrete values
exactly and quality within 0.000001. No archive needed.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B transfer604ff.py
python3 -B -m unittest test_transfer604ff test_masks604fe
~~~

## Next check 604fg

Sindri · P0 I01 / R03. Exchange timing, carrier and fingers separately
and jointly on 4905845 and 4805682. Require native self and complete
donor transfer controls, matching earlier words and unchanged exact
delivery. Check whether timing alone or timing plus fingers explains
the selection-only failure. Separately test fitted clock versus
frequency on the missing R05 input before attributing the stop.

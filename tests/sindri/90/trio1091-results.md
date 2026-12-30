# 1091 · Three correct released bits revert together at step 703

December 30 · Sindri · P0 I22 Playback · Preliminary [history check](older1090-results.md#next-check-1091).
**The error trio recurs.** On 9680101 omitting repeat 1, all three
bits 662–664 were already wrong in the winner at 664. Each was
correct when released at 696, 697 and 698 respectively. The only
subsequent flip for each occurred at 703. All three then stayed
wrong through terminal traceback. Reject first appearance at 703.
These changes occur in reconstructed winners. Released bytes
are unchanged.

| Step | Released errors corrected | Correct released positions broken | Prefix errors through prior release after switch |
|---|---|---|---|
| 691 | 651, 655 | 648, 649 | 647, 648, 649, 652 |
| 703 | 647, 652, 657, 658, 661, 665, 666 | 662, 663, 664 | 662, 663, 664 |

The same switches also restore previously correct releases that
an intervening winner had damaged. Step 691 restores 650 and step
703 restores 648 and 649. Neither switch reintroduces an error
that was already wrong at release.

With repeat 0 omitted on 9680101 neither switch changed the
correctness of previously released bits at these steps. Nine
errors remained at termination. Neither omission on 9680102
had any released or terminal error. Across those three controls
the trio never flipped and was always correct. These are dependent
deletions on saved playback metrics. No live latency decision.

After [1033 setup](specificity1033-results.md), require all
[observer](trio1091.py) checks, exact sets and trio starts
664 and 703 on the affected trace only.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/trio1091.py "$D/obs1033"
~~~

## Next check 1092

Using the saved metrics and [1085](gap1085.py) forced-bit costs,
distinguish ties from strict preferences for 662–664 at release,
702, 703 and termination. Require forced minima to reproduce each
winner cost and contrast the same steps on the three controls.
If ties cannot explain reversion, identify when each competing
path first lost strict support. Keep release policy unchanged.

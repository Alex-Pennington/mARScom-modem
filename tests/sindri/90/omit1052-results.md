# 1052 · Eight abstentions with truth withheld, one earlier counterexample

December 29 · Sindri · P0 I22 Playback · Preliminary. The
[negative control](ties1051-results.md#next-check-1052) passed locally.
The strict split comparison correctly preferred truth on all eight
original observations. With the true word removed, no remaining
word beat every other word on both intervals. Reused saved traces.
Truth was used to construct the negative control, never to score.

| Source | Wrong options left | Exact with truth | Abstained without truth |
|---|---:|---:|---:|
| 10030101 intact | 4 | 1/1 | 1/1 |
| 10030102 intact | 4 | 1/1 | 1/1 |
| 10500101 noisy | 4 | 3/3 | 3/3 |
| 10500102 noisy | 7 | 3/3 | 3/3 |

**Keep the integrity decision open.** The three timings share one
recording and list per noisy seed. On 10500102 the reduced options
are exactly the initial [1050](fresh1050-results.md) list. These are
four signals, with no additional independent confirmations. The
[1048](pool1048-results.md) 10030101 noisy list already demonstrates
a false preference with seven errors at every timing when truth
is absent. Removing its correct [1049](offer1049-results.md) addition
returns that same failing list. Never pool it away or repeat it.
No receiver admission, blind null test or independent evidence of
benefit over the extra word alone. No preliminary receiver pass.

After [1051](ties1051-results.md) and [1050](fresh1050-results.md)
use the [negative control](omit1052.py) from the modem root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/omit1052.py "$D" "$FRESH" "$D/trace1023" "$D/cache1050"
```

Require the table exactly. The two fresh recordings use their
original native, positive and negative quarter-sample views.

## Next check 1053

Test whether one-bit neighbors expose the false local optimum on
10030101. Use the existing seven-error winner and the exact 1049
addition separately as fixed anchors. Re-render the one-bit neighbors
at their seven differing positions for diagnosis only. Score each
against its anchor on native full PCM and both timing variants using
the fixed two-interval rule. Require at least one strict improvement
over the wrong anchor at all timings and zero improvements over the
exact anchor. These positions are selected offline. A pass needs a
blind way to propose positions before any candidate screen. If no
neighbor wins, reject this local check and measure coupled bit moves.

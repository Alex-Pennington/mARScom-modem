# 603ap · 113 false marker templates beat a damaged received word on both scores

December 29 · Sindri · P0 I20 · Preliminary [negative control](interior603ao-results.md#next-check-603ap).
Keep the EOM check unchanged. A better fit and prediction than a
damaged word cannot establish that the message ended.

The [observer](damaged603ap.py) checks every complete word damaged
by either archived arm on 4806902, 4802289 and the seven wrong
603af channel controls. All 11 words precede the real EOM. The
instrumented trial matches the uninstrumented 603af record on all
nine signals. Compare 256 early marker templates per block.

The first diagnostic produced flat scores on eight blocks. At zero
detected path delay the two template columns coincide. The revised
observer uses one complex gain there, keeping the two-column estimator
at nonzero delay. This is a diagnostic model change. No receiver
code or threshold changed. Interpret the groups separately.

| Detected delay | Blocks | Trial words still wrong | Unique byte agreement | Both lead thresholds met |
|---|---:|---:|---:|---:|
| Nonzero | 3 | 0 | 0 | 0 |
| Zero | 8 | 7 | 0 | 0 |

The three nonzero-delay words came from 4806902 block 2 and 4802289
blocks 0 and 4. The zero-delay set includes 4803161, 4805429,
4809155, 4901541, 4902513, 4902675 (two blocks) and 4909479.
Only 4805429 was repaired in this set.

On 4809155 block 2 the trial has 23 wrong bits. The best early
template fit exceeds the received score by 0.01314896 and the best
prediction by 0.01038429. Relative to the transmitted word those
maxima differ by +0.00579483 and −0.00844835. The two maxima do
not establish a common winner. A [joint check](joint603ap.py)
counts 216 strict fit wins, 121 prediction wins and **113 winning
both** against the received word. The largest minimum advantage
is 0.007773410. That quantity compares to the received word.
The frozen byte leads instead compare each maximum with its
runner-up among marker templates.

Reject simple joint improvement. The stricter consensus screen
survived these selected negatives but has no matched positive at
zero detected delay. The 113 alternatives share one observation.
None was delivered. This does not estimate a false completion rate.

After [603af setup](restrict603af-results.md) require exact counts,
unchanged records and absolute score tolerance 0.000001.

~~~sh
python3 -B "$PYTHONPATH/damaged603ap.py" "$PWD/wid0-exports" damaged603ap restrict603af/probe
python3 -B "$PYTHONPATH/joint603ap.py" "$PWD/wid0-exports" damaged603ap/probe
python3 -B -m unittest test_marker603ak
~~~

## Next check 603aq

Test whether the one-column conditional score even retains known
true endpoints. Select the first two primary exact stock and veto
pairs per architecture in the 603af channel cell with one final
payload byte before the marker, no recovery and confirmed zero
detected delay. Record shortfalls without widening the cell.
Require the transmitted byte uniquely first on both scores and
both frozen 603am leads on every true end, no such pass on the
preceding full block, and unchanged trial output. Stop on failure.
No marker insertion or admission.

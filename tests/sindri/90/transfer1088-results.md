# 1088 · Five controls do not expose the prefix-switch failure

December 30 · Sindri · P0 I22 Playback · Preliminary [frozen check](switch1087-results.md#next-check-1088).
[Replay](transfer1088.py) at full strength uses half feedback and
deletes repeat 1 before clipping. Reconstruct each release from the
winner at bit index plus 34 and each terminal bit from the final
winner. Check adjacent steps for at least two already released
wrong bits corrected together, counting any concurrent damage.

| Saved controls | Cases | Rolling / terminal errors intact | Rolling / terminal errors with omission | Qualifying switches |
|---|---:|---|---|---:|
| 10500101 | 1 | 0 / 0 | 0 / 0 | 0 |
| 10690101 and 10690102 noise | 2 | 0 / 0 | 0 / 0 | 0 |
| Same two intact | 2 | 0 / 0 | 0 / 0 | 0 |

All ten 1,920-bit reconstructions matched. No exposure to rolling
errors here, so concurrent harm conditional on a switch cannot be
estimated. No latency change, transfer claim or decoder gain.

After [1050](fresh1050-results.md#reproduction) and [1069](fresh1069-results.md)
require exact counts. The unit test checks the release cutoff and harm.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/transfer1088.py "$D/cache1050" "$D/cache1069"
(cd tests/sindri/90 && python3 -B -m unittest test_transfer1088)
~~~

## Next check 1089

Use only the other three single deletions (0, 2, 3) on these five
controls at full strength and half feedback. Require path parity.
Separate coherent terminal errors from rolling-only errors, count
group corrections and any newly damaged committed bits. If no
exposure, stop single-deletion transfer on this set.

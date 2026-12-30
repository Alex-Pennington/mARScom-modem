# 1071 · Shared erasures explain only two of four wrong singleton sets

December 29 · Sindri · P0 I22 Playback · Preliminary
[frozen check](timing1070-results.md#next-check-1071).

The [enumerator](ambiguity1071.py) flips each subset of payload bits
in the interval starting at 657, re-encodes and compares every
nonerased coded position. For 3, 6, 7 and 8 trellis steps, respectively
1, 1, 2 and 4 words including truth match outside the interval.
The last six input bits determine the next encoder state.

| Seed | Steps | Errors after erasure | Differing coded bits still supported | Errors at one eighth |
|---|---:|---|---:|---|
| 10500101 | 3 | 0 | 0 | 0 |
| 10500101 | 6 | 0 | 0 | 0 |
| 10500101 | 7 | 1 | 0 | 0 |
| 10500101 | 8 | 2 | 0 | 0 |
| 10500102 | 3 | 0 | 0 | 0 |
| 10500102 | 6 | empty | — | 0 and 7 |
| 10500102 | 7 | 3 | 3 | 3 |
| 10500102 | 8 | 2 | 2 | empty |

On 10500101 both wrong words are in the indistinguishable set.
On 10500102 neither is. Support counts differences with any nonzero
repeat evidence across stock, half and quarter projections. It says
nothing about the sign or total path cost. With truncation to one
eighth, all ten coded differences for the three-error choice have
support. Reject unavoidable erasure ambiguity as the full explanation.
These artificial changes follow tracking and never enter the receiver.

After [1050 setup](fresh1050-results.md#reproduction) require exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/ambiguity1071.py "$D/cache1050"
~~~

## Next check 1072

For 10500102 at seven steps, separate the costs inside and outside
the interval for each supporting projection. Compare selected versus
true re-encoded paths under the clipped summed rows after erasure
and one-eighth scaling. Confirm with independent direct costs. Use
10500101 erased as a tie control. Require a strict advantage across
every supporting projection to attribute failure to shared scoring.
Otherwise inspect rolling traceback or ties. No receiver runs.

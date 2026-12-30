# 1078 · No adjacent two-bit excursion on five disjoint traces

December 29 · Sindri · P0 I22 Playback · Preliminary [transfer check](joint1077-results.md#next-check-1078).

The [observer](transient1078.py) tracks the adjacent pair in winning
prefixes at releases i+34, i+35 and one step later. Require both
bits to change and then return together. It checks every rolling
and terminal bit against the existing implementation. The 10500102
positive control on projection 01 gives exactly one event at 636.

| Saved trace | Projections with any event / tested |
|---|---:|
| 10500101 native noise | 0/14 |
| 10690101 noise | 0/14 |
| 10690102 noise | 0/14 |
| 10690101 intact | 0/14 |
| 10690102 intact | 0/14 |

No transfer on these correlated projections. This does not bound
other kinds of early decisions. Retain the 10500102 reproducer.
A short synthetic history exposed an insufficient length guard
in the observer. It now requires the last return step. Actual
traces already included it. Tests cover every two-bit trajectory,
the final pair and short input.

After [1050](fresh1050-results.md#reproduction) and
[1069](fresh1069-results.md) require exact counts.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/transient1078.py "$D/cache1050" "$D/cache1069"
(cd tests/sindri/90 && python3 -B -m unittest test_transient1078)
~~~

## Next check 1079

Compare full terminal versus lag-34 projection intersections
on native 10500102 and the same five disjoint traces. Count all
changed projections, lost exact words and wrong rivals. Test whether
the exact singleton depends on rolling inconsistency. Keep full
half feedback separate and do not change any release.

# 1087 · A single prefix switch resolves all eight committed errors

December 30 · Sindri · P0 I22 Playback · Preliminary [history check](group1086-results.md#next-check-1087).
The [observer](switch1087.py) verifies every rolling and terminal
bit at full strength on 10500102 with half feedback. Compare
the best prefix at 676 with the first 677 bits of the next winner.
The terminal reconstruction is exact in both conditions.

With repeat 1 omitted, the winner at 676 agrees with all released
bits through 642, including the eight errors at 632, 633, 636–639,
641 and 642. It has 25 more errors in the unreleased portion.
At 677 the entire winner matches truth. All 33 changes in the
shared prefix are corrections, none damages a correct bit. At
this step the latest released bit is 643 and is correct. The
eight earlier errors remain in rolling output. With repeat 1
intact both prefixes and the rolling output are exact.

This accounts for the group without invoking a mixture of earlier
paths. It does not establish that a fixed delay is sufficient across
inputs or that a completed message would be accepted.

After [1050 setup](fresh1050-results.md#reproduction) require exact
bit sets, counts and all path assertions.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/switch1087.py "$D/cache1050"
~~~

## Next check 1088

Treat 10500102 as discovery. Using only the five existing
[1078 controls](transient1078-results.md), compare full half feedback
with repeat 1 omitted. Identify any adjacent prefix switch that
reverses at least two already released errors together. Count any
concurrent damage to previously correct bits. Reconstruct every
rolling and terminal output before comparing. Report no exposure
separately from no harm. No decoder or latency change.

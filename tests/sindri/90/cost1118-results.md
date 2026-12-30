# 1118 · Both wrong paths overcome their 16-unit deficit at observation 1401

December 30 · Sindri · P0 I22 · Preliminary [cost check](prefix1117-results.md#next-check-1118).
On 9680101, for each of the four additional site contrasts, the
unique wrong winner for bit 655 at 699 has a best extension 74
above the new minimum. Both incoming wrong paths are 16 behind
through 699. Observation 1400 contributes no difference. At 1401
each saves 90, giving the same net 74. Neither is an extension
of the previous winner.

On all four 9680102 controls the unique wrong optimum extends
without loss. The [comparison](cost1118.py) traces every best
predecessor, checks both extensions and verifies the forced cost
history and the contribution sum. This explains the tie within
the wrong side. It does not establish a release reversal.

After [1033 setup](specificity1033-results.md) require exact costs.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cost1118.py "$D/obs1033"
~~~

## Next check 1119

I22, Sindri. Check whether the same 90 saving also affects the
correct side. Compare full forced gaps at 700 before and after
zeroing 1401, including path replacements on both sides. Check
all four bits, all site contrasts and the second source. Do not
treat a cost change within one side as an integrity change.

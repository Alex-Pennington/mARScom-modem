# 715 · Smooth gain tracking on uncoded 64-QAM

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/eb48a55c2274495515f9e06928a5e03dddde504e/SINDRI_BACKLOG.md)

**Reject.** Four of ten wrong payloads remained wrong on the fresh
C12800US draws, even though bit errors fell from 210 to four. Two
originally correct symbols became wrong there. One previously exact
payload was lost on retained controls. This first-block reslicing study
does not measure live delivery or recompute EOM.

## Test

[Trace back](path715.py) the minimum-cost path over 256 symbols.
At gain g the observation cost is the minimum squared distance to
g times any of the 64 points plus 0.001(g−1)². Gains run from 0.50
to 1.20 in 0.01 increments. Add four times the squared change between
successive gains and forbid changes over 0.02. No known dip position,
transmitted labels or native decisions enter this fit. Verify the
objective by reslicing, compare against unity and cross-check three
short paths by exhaustive enumeration. Divide by the fitted gain.
For the second test apply [714](phase714.py) with radius eight on the
normalized observations and their new labels, omitting center phase.

[Four fresh seeds](hold715.py) use the [712](residual712-results.md)
observer with intact, quarter level and short controls and floors
.90, .82, .74 and .66. Native file and stream agree throughout. All
28 delivered clean with EOM, including the ten wrongs. Verify their
native XOR bit totals and symbol locations against payload truth.
Rows sharing a seed are dependent. Retained groups are separate.

| Group | Native bits wrong | Gain only | Gain + neighbors | Fully corrected by each | Exact losses by each | New errors by each in symbols |
|---|---:|---:|---:|---|---:|---:|
|712|123|7|7|5 and 5 of 9|1 / 19|4|
|713|184|2|1|7 and 8 of 9|0 / 19|1|
|715 fresh|210|5|4|6 and 6 of 10|0 / 18|2|

No short tail changes. Neighbor subtraction fixed 7130103/.65 symbol
126 and 7150104/.66 symbol 110. It retained the correct decisions at
7130103/.65 symbol 105 and 7130104/.75 symbol 110.

| Fresh residual | Index | Gain | Target | Native | With either fit |
|---|---:|---:|---:|---:|---:|
|7150102/.82|87|.84|14|14|15|
|7150102/.74|87|.75|14|30|15|
|7150104/.74|99|.84|43|43|41|
|7150104/.66|112|.92|41|43|43|

The retained loss was 7120104/.90 at index 226. Estimated gain .94
changed 49 to 48. The same new error occurred at .85, .80 and .70.
7130101/.65 introduced one at 116. Next remove the target's own
contribution from each path estimate and test whether local bias
accounts for these failures. Require zero new errors, losses, changed
endings or remaining wrongs before any integration.

## Reproduction

Use the [713 setup](hold713-results.md#reproduction), retaining both
earlier scratch outputs. Capture the new seeds once, outside Git.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/hold715.py" . "$job" > "$d/hold715"
python3 -B "$p/path715.py" . "$d/res712" "$d/hold713" "$d/hold715"
```

Require exact counts. Vectors list bit errors, full corrections, exact
losses, introduced symbol errors and short tail changes. Residual rows
give seed and floor, index, gain, target, native, gain only and combined.

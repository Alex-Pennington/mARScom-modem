# 714 · Which part of the local fit changes a C12800US decision?

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0a986eb6556a6c772fffa939c330f6b75d1d9c85/SINDRI_BACKLOG.md)

**Reject all variants.** Across the 56 retained [712](residual712-results.md)
and [713](hold713-results.md) inputs, 18 clean deliveries had 307 wrong
bits. No rule restored more than five messages. The inputs share eight
seeds and are diagnostic. We resliced only the first 256 symbols offline.
No live delivery, receiver change or independent validation is claimed.

## Decomposition

[Fit](window714.py) the same three coefficients as [713](local713.py)
with radius 4, 8 or 16. Exclude every training row containing the tested
symbol. Keep the identity prior of weight two. Compare division by the
center alone to adding left, right or both cancellation terms using
the same fit. Rerun with intact predictor labels only to diagnose the
role of bad labels. Check against augmented least squares at each
index of interest and against the prior solver throughout at radius 8.

| Seed / floor / index | Target | Native | Center | Center + left | Center + right | Both | Both with intact predictors |
|---|---:|---:|---:|---:|---:|---:|---:|
|7130103 / .65 / 105|21|21|21|23|21|23|21|
|7130103 / .65 / 126|42|46|46|42|46|42|42|
|7130104 / .75 / 110|52|52|20|20|20|20|20|

At radius 8 the left term helps at 126 and harms at 105. With native
labels radius 16 preserves 105 but misses 126. Both 4 and 16 preserve
110 with native labels, yet 16 still breaks 110 with intact labels.
[Separate the center phase from its magnitude](phase714.py).
Phase alone breaks 110. Using magnitude alone after complex neighbor
subtraction preserves 110 and corrects 126 at radius 8 but still breaks 105.

| Rule | Wrong bits | Fully corrected / 18 | Exact losses / 38 | Newly wrong symbols |
|---|---:|---:|---:|---:|
|Full 4|257|2|2|24|
|Full 8|209|3|0|10|
|Full 16|187|5|0|3|
|Unanimous|243|2|0|0|
|Majority|209|3|0|2|
|Omit phase 4|255|3|2|22|
|Omit phase 8|211|4|0|6|
|Omit phase 16|186|5|0|1|
|Magnitude alone 16|183|4|0|0|

Votes use the three full estimates and retain native on no consensus.
No short tail changed. Next test a smooth gain path without hard predictor
training, then add neighbor cancellation to test the known sign error
at 126. Require all wrong payloads restored without introduced errors,
lost controls or tail changes before any broader validation.

## Reproduction

Use the [713 scratch setup](hold713-results.md#reproduction) and retained
observations. From the research root run

```sh
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/window714.py" . "$d/res712" "$d/hold713"
python3 -B "$p/phase714.py" . "$d/res712" "$d/hold713"
```

Require exact counts. Sum group vectors in table column order plus
short tail changes. Window outputs list three radii then votes. Phase
outputs group by radius then phase alone, magnitude alone and both
neighbors without center phase. Positive squared distance margins
favor the sent point. Intact predictor totals cover damaged inputs only.

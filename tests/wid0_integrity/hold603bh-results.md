# 603bh · Training-only disagreement flags three correct deliveries

December 30 · Sindri · P0 I20 · Preliminary [disjoint challenge](union603bg-results.md#next-check-603bh).
**Reject training-only disagreement as a lossless veto.** The
[driver](hold603bh.py) selects the first and last remaining exact
pair with stock changes per origin and residual length at the lowest
available SNR, −5 dB throughout. Cell counts exclude earlier
controls. Both arms give the same results. All 16 normalized
records match. Blocks start at zero.

| Origin / residual | Eligible / at −5 | Seed | Partial block | Recovered blocks | Changed | Training differences in payload / marker |
|---|---|---:|---:|---|---:|---|
| ARM64 / 3 | 10 / 2 | 4803936 | 11 | 11 | 11 | 12 / 9 and 9 / 1 |
| ARM64 / 3 | 10 / 2 | 4805861 | 7 | 3 | 3 | none |
| ARM64 / 4 | 13 / 4 | 4801506 | 7 | 5 | 5 | none |
| ARM64 / 4 | 13 / 4 | 4806029 | 3 | 3 | 3 | 17 / 3 and 18 / 3 |
| x86_64 / 3 | 14 / 4 | 4902935 | 3 | 0, 1 | 1 | none |
| x86_64 / 3 | 14 / 4 | 4906024 | 5 | 5 | 5 | 0 / 0 and 15 / 8 |
| x86_64 / 4 | 6 / 5 | 4905860 | 9 | 3 | 3 | none |
| x86_64 / 4 | 6 / 5 | 4908945 | 4 | 1, 4 | 1 | none |

Four of eight pairs had recovery on the final payload word. All
three actual last-word repairs would be flagged. Both training
decisions are wrong on two of them. This is selected stress
evidence, not an error-rate estimate. Keep protections unchanged.

Post hoc, each training result disagreeing on payload here also
disagrees on marker bits. Requiring the same training result to
match the embedded marker and disagree on payload would spare all
eight and still flag [all six shared wrongs](union603bg-results.md)
by their recorded distances. This observation uses the failures
that motivated it. It has no independent validation here.

After [603bf setup](exposed603bf-results.md), reuse the same
external probe and require exact table values. The final two
distance pairs in each output refer to the two training decisions.

~~~sh
python3 -B "$PYTHONPATH/hold603bh.py" "$PWD/wid0-exports" exposed603bf/probe
python3 -B -m unittest test_hold603bh
~~~

## Next check 603bi

On the seven remaining −5 dB exact pairs in these cells, test the
joint marker-match and payload-disagreement warning separately
for each training decision, combining by OR. Exclude all prior
controls. Require full parity, zero false flags and direct evidence
of partial-word overwrites. If none occur, classify exposure as
insufficient. Do not change any delivery or marker decision.

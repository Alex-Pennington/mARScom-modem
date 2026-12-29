# 743 · Noise uncertainty explains only part of the timing error

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/29c80af4bc57027abc04fa94f3f01650767a8e00/SINDRI_BACKLOG.md)

**Reject despite the perfect fresh subset.** Averaging noise models
restored five timing choices relative to the fixed model on the
737 and 742 draws. Eight one-sample errors remained, including four
displaced exact centers relative to the original 737 rule. There were
no missed detections or false flags among the 144 negative controls.
No release or delivery was tested.

| Group | RMS | Exact 737 / fixed / mixture | Mixture gains / losses vs 737 |
|---|---:|---:|---:|
| Two prior 736 | 0 | 1 / 2 / 2 | 1 / 0 |
| 737 | 0 | 11 / 11 / 12 | 1 / 0 |
| 737 | 1 | 11 / 11 / 11 | 1 / 1 |
| 737 | 4 | 7 / 9 / 10 | 3 / 0 |
| 742 | 0 | 11 / 11 / 12 | 1 / 0 |
| 742 | 1 | 12 / 10 / 11 | 0 / 1 |
| 742 | 4 | 9 / 7 / 8 | 1 / 2 |
| Fresh 743 | 0 | 11 / 12 / 12 | 1 / 0 |
| Fresh 743 | 1 | 12 / 12 / 12 | 0 / 0 |
| Fresh 743 | 4 | 10 / 12 / 12 | 2 / 0 |

Each ordinary row has 12 fades on four payload seeds. Repeated
measurements are correlated. The new errors against 737 were
7370101 center and 7420104 early at RMS 1, and 7420102 late
and 7420104 late at RMS 4. Check whether score gaps can resolve
disagreements. Neither score is an integrity check.

## Reproduction

Use [742](likelihood742-results.md#reproduction) and its saved log.
The [driver](mixture743.py) checks all previous choices, adds seeds
7430101–104 and holds the signal covariance and search fixed.
For each offset combine the six Gaussian likelihoods with equal
weights by log-sum-exp. Use pre-fade RMS 0 or 900 and post-fade
0, 1 or 4 with uniform quantization variance 1/12 added. This is
an approximation to rounded PCM. No noise labels enter selection.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/mixture743.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" > "$d/mixture743"
python3 -B "$p" check "$d/noise737" "$d/mixture743"
```

Expect 254 paired rows and the counts above. The initial 1e−10
whitening check stopped before scoring. At zero added noise before
and after fading the covariance condition number reached 1.07e7,
with maximum numerical residual 3.50e−10 across offsets. Allow 1e−9
only on that component. Retain 1e−10 for all others and verify inverse
times Cholesky factor to 1e−10 on every component. No timing tolerances
changed. Keep logs outside Git.

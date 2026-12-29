# 742 · Longer-window timing fails on disjoint draws

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/b9268f5831be29fb7285403339d93b189b5924ec/SINDRI_BACKLOG.md)

**Reject.** Among 36 disjoint fade conditions the new estimator
lost four exact centers without correcting any prior timing miss.
The 36 use four independent payload seeds with repeated conditions,
so do not treat them as independent trials. No receiver was scored.

| Seeds | Added RMS | 737 rule exact → 742 rule exact | Gains / losses | Final absolute sum / max, samples |
|---|---:|---:|---:|---:|
| Prior 736 pair | 0 | 1 → 2 | 1 / 0 | 0 / 0 |
| 737 | 0 | 11 → 11 | 0 / 0 | 1 / 1 |
| 737 | 1 | 11 → 11 | 1 / 1 | 1 / 1 |
| 737 | 4 | 7 → 9 | 2 / 0 | 5 / 3 |
| Fresh 742 | 0 | 11 → 11 | 0 / 0 | 1 / 1 |
| Fresh 742 | 1 | 12 → 10 | 0 / 2 | 2 / 1 |
| Fresh 742 | 4 | 9 → 7 | 0 / 2 | 5 / 1 |

All fades were detected. The unchanged detector flagged none of
the 48 prior or 48 fresh negative controls. The fresh displacements
were 7420104 early and late at RMS 1, then 7420102 and 7420104 late
at RMS 4. All four had noise before fading.

## Method and reproduction

Use [737](noise737-results.md#reproduction) plus NumPy 2.3.5.
New seeds 7420101–104 use the same conditions and noise pairing.
The [estimator](likelihood742.py) compares offsets −6 through +6
from 737 on a fixed 65-sample window. Approximate the
[transmitter](../../../third_party/m110b-appc/src/appc_tx.cpp)
by stationary raised cosine covariance at 2400 baud, rolloff 0.35,
1800 Hz carrier and 8000 counts RMS. Add 900 RMS white noise before
multiplying by the assumed fade and 4 RMS after. Minimize whitened
energy plus log determinant. The score gap is a model diagnostic.
No transmitted samples or actual noise labels enter scoring.
Next average over plausible noise levels to test model mismatch.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/likelihood742.py
python3 -B "$p" . "$job" "$d/noise737" > "$d/likelihood742"
python3 -B "$p" check "$d/noise737" "$d/likelihood742"
```

Require 170 ordered fit rows, exact counts above and whitened model
covariance within 1e−10 of identity. Keep traces outside Git.

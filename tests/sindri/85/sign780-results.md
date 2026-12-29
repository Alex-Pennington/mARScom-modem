# 780 · Local polarity matters even at identical sample power

December 29 · Sindri · I25 and I23 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a502be4f40f1bd41442621bba6ca76768261df42/SINDRI_BACKLOG.md)

**Reject a power-only explanation. Keep recovery off.** On fresh
12800US inputs, reverse the sign after noise for 64 samples starting
at data symbol 208 of the first frame. Each squared sample is unchanged.
The entire follower reversed is an exact control. The local reversal
produces 40 and 41 wrong bits on seed 7800201 and 37 and 44 on
7800202 (full and partial sync, respectively). Each delivered follower
has a clean EOM at 3840 bits, no reported erasure and minimum block
SNR at least 29.28 dB. The first report and bits match across arms.

| Join and input | Off | Direct | Probes |
|---|---:|---:|---:|
| Inside, unchanged or reversed throughout | 0/8 | 4/8 exact | 8/8 exact |
| Inside, local reversal | 0/4 | 2/4 wrong | 4/4 wrong |
| Outside, unchanged or reversed throughout | 8/8 exact | 8/8 exact | 8/8 exact |
| Outside, local reversal | 4/4 wrong | 4/4 wrong | 4/4 wrong |

Uncounted reports were absent. Direct only adds full-sync bursts.
Every recovered output matched the bytes of stock at outside placement.
No stock exact loss. Recovery exposes the same uncoded error as stock
outside. Added errors do not require the amplitude change in [779](smooth779-results.md).
This is a constructed phase discontinuity on two paired seeds, with no
field rate, streaming or coded-mode inference. No receiver edits or rerun
of the 49 protected recoveries. Next separate the two abrupt boundaries
from the reversed interior using phase-continuous transitions at matched
gain and identical noise.

## Reproduction

Use Linux x86_64, Python 3.12, Git and GCC 14.2 on this branch.

```sh
git fetch origin main
python3 -B tests/sindri/85/sign780.py .
```

The [driver](sign780.py) uses 779's pinned 7277795 build, noise
and joins 8185 and 39385. Each output row gives seed, blanked sync
symbols, condition (0 intact, 1 whole, 2 local), join, first end,
arm (0 off, 1 direct, 2 probes), bit errors (−1 absent), detection
metric, minimum block SNR and clean flag. Require 72 observations,
all assertions and the counts above.

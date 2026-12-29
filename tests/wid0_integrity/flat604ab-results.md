# 604ab · Whole-message WID 0 comparison for ARM64 validation

December 29 · Sindri · P0 I03 / I01 · **preliminary**, offline
[screen](trend604aa-results.md#next-diagnostic-604ab). Keep the factor-2
RAKE, acquisition, first pass, carrier loop and endpoint rules. In every
40-symbol word use unity instead of the cumulative carrier rotation
when storing correlations for coherent rescoring. No special word or
seed in the receiver. No production edit.

| Synthetic case | SNR dB | EOM both | Stock errors | Trial errors |
|---|---:|---:|---:|---:|
| 4804433 mask 6 | +8 | 432 | 0 | 0 |
| 4804433 mask 7 | +8 | 432 | 17 | 0 |
| 4806238 | −3 | 112 | 0 | 0 |
| 4804272 | −3 | 272 | 24 | 24 |
| 4901698 | −3 | 400 | 0 | 0 |
| 4905129 | −3 | 432 | 27 | 0 |

Two selected recordings share one seed, exact 1/2 to 2/2. Four
disjoint export controls selected by original outcome, 2/4 to 3/4.
No lost exact, new wrong, changed wrong or marker change. The remaining
wrong bytes are identical. One discordant pair in each stratum, neither
a population estimate nor independent confirmation. No recovery calls.
The original [probe](flat604ab.py) first used a word-9 generator that
aborted on the short control before replay. Retained the original
generator for unmodified controls and verified baseline parity.

## Public reproduction

Linux x86-64 Debian GCC 14.2, Python 3.12 standard library, Git.
From the root of this commit run

```sh
D=$(mktemp -d)
P=tests/wid0_integrity
python3 -B "$P/kit604ab.py" "$D/paired"
python3 -B "$P/screen604ab.py" "$D/paired"
```

[Build and patch](kit604ab.py) · [synthetic fixture](paired604ab.cpp)
· [frozen inputs and checks](screen604ab.py). Both arms receive one
generated waveform. The public build with the pinned stock header
reproduced the full table plus a clean exact 120-bit smoke here.
Require exact results. No export files needed. The fixture shares
waveform tables with the receiver. No interoperability claim.

## Frozen ARM64 screen

Only sindri-wid0-flat-arm64. One smoke, six reproductions, 24 new
seeds 29126401 through 29126424 at −3 and +8 dB, 24 matched nulls.
Require both smoke exact, complete valid pairs and table reproduction.
Report any architecture disagreement separately. For 48 fresh signals
require at least one exact gain, no lost exacts, new or changed wrongs,
lost deliveries or endpoint change on a retained delivery. Neither arm
may deliver on a null. Missing coverage is inconclusive. Count new
exact deliveries separately from repaired wrongs. Compare by seed,
including paired losses, CPU, memory and timing. Stop promotion on
any failure. This is an ARM screening decision only. Keep 4804272
open and inspect any new disagreements before further work.

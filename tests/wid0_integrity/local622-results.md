# 622 — Localized additive interference yields refinement, no fresh overwrite positive

**Decision: defer further W0 overwrite-ranking searches until distinct positive evidence.** [Frozen plan](local622-plan.md) and [generator](local622.py) published before execution at `5ed5978a3be85c9dcd05c026790c518de0b3944c`. Real in-channel filtered pulse on second payload word vs the identical energy and sequence two words later, same physical wanted/direct/echo/noise. Native unchanged factor 2, source subtree 6bac8a90f66ceb6035023f95cac16c25505a1010, 603/607 trace-only build. No policy or ranking change.

24 distinct waveforms, four independent prospective seed clusters. 24/24 trace-off/on native stdout and inherited stderr identical. 4/4 target-twin states match base at entry and all four actual target hashes change; 4/4 off-time states match base and target hashes remain identical. Physical prefixes and suffixes match exactly outside each added burst; same pulse and energy (by generator construction). No raw traces/audio in Git.

| Arm | Exact /4 | EOM /4 | Acquired /4 | Recovery calls | Changed words |
|---|---:|---:|---:|---:|---:|
| Stable | 3 | 3 | 4 | 1 | 0 |
| 6 dB cleaner | 4 | 4 | 4 | 0 | 0 |
| Additive target | 3 | 3 | 4 | 3 | 0 |
| Identical off-time pulse | 3 | 3 | 4 | 2 | 0 |
| Noise-only | 0 | 0 | 4 | 0 | 0 |
| Noise + pulse | 0 | 0 | 4 | 0 | 0 |

13/16 signal exact and eight nulls no EOM. No physical target/off-time exact gains, losses, or new wrong EOM relative to stable. 1/4 cleaner gain is a changed-noise condition, not a decoder improvement. Six eligible recovery calls, no winner change; three repeated block-0 calls in the matched 6220104 group identical (same prior inputs; not independent). First/refined/final native wrong-bit counts for localized eligible calls: 6220102 target block 1 5→0→0; 6220103 target block 1 23→0→0 and off-time block 3 15→0→0. 6220102 off-time block 3 6→0→0 without recovery. All these final payloads exact, no neighboring errors. The off-time 6220103 exact kept word has negative chronological held score −0.0087384; held sign alone still cannot certify integrity. Actual native overwrite changed-to-exact **zero**. Do not confuse ordinary refinement with a later native winner change.

**New recovery residual within existing W0/I02/R04 mechanism:** 6220104 stable, on-time and off-time all abort after word 1 without EOM. Block 0 refined exact 19→0, same eligible native winner unchanged. Block 1 stable/off-time 18→19→19 errors; on-time 20→14→14, no native recovery at that word and no EOM. Cleaner exact. This is a failure to complete, not a wrong delivery, and no receiver change. Retain as a case for distinctly justified future eligibility/weak-word analysis, not a reason to bypass guards. 611 retained exact positive and 607/612 harmful overlaps still matter; 607/612/614/616/622 searches have not provided an independent changed-to-exact positive. No new gate, no repeat panel, no Pi. Continue I13 distinct native trellis/committed-path vs max-log reliability diagnosis with limited original wrong-good controls and new speech envelope groups. Preserve factor 2 and all 49/25/21 and integrity protections.

## Reproduce
From public frozen checkout, Linux x86_64 GCC 14.2.0, Python 3.12.16, NumPy/SciPy:
```sh
git checkout 5ed5978a3be85c9dcd05c026790c518de0b3944c
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B tests/wid0_integrity/local622.py --root "$PWD" --out /tmp/622-replay
```
Require 24 rows, 24/24 trace identity, 8/8 paired prior-state parity, all 4 on-time changed target and all 4 off-time unchanged target hashes, counts above. No full native endpoint study repeat, no ARM verification or deployability claim.

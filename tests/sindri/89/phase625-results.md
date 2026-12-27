# 625 — held-neighborhood coherent pilot residual shadow does not repair selected wrongs

**Decision: reject this frozen shadow; I13 remains P0.** [Frozen plan](phase625-plan.md), [driver](phase625.py) published at `7c50fe6489ce6d7f0d5c4bf85d7408c10454b3b6` before measurements. Source c742cd545d02e58e4d5e42a8aeceaa887a60440d. No native output selection or default change, no ARM candidate.

Eight unique deterministic native waveforms, 4/4 old public report fields match, 2/2 fresh paired clean/speech same underlying wanted/noise hashes and distinct speech-mixture hashes. **8/8** full selected native code replay identities (actual information and scored code, re-encode, payload, marker, p/p_block, reliability, verdict), all with true EOM at bit 3600. Frozen residual shadow modifies 13,164 full-code soft values in total on six coherent selected cases; 20,564 active physical sets, 3,340–3,480 per coherent case. Both clean selected primary RAKE controls unchanged (zero active coherent sets). All shadow verdicts accepted, 450 bytes, true marker; the two original wrongs remain wrong.

| Seed/control | Native→shadow payload errors | Active sets | Changed full-code soft values |
|---|---:|---:|---:|
| 11499 old wrong −25 dB SIR | 12→12 | 3427 | 2780 |
| 10083 old exact −25 | 0→0 | 3476 | 2021 |
| 11524 old wrong −25 | 2→2 | 3408 | 1643 |
| 10070 old exact −25 | 0→0 | 3480 | 2476 |
| 6250101 clean | 0→0 | 0 | 0 |
| 6250101 speech −27 | 0→0 | 3433 | 2644 |
| 6250102 clean | 0→0 | 0 | 0 |
| 6250102 speech −34 | 0→0 | 3340 | 1600 |

6/8 exact native and shadow, two selected native wrongs retained, zero paired gains/losses/new wrong/extra on this diagnostic. Fresh speech groups all exact natively; no independent positive. Do not confuse this with a native candidate or general performance estimate. The frozen local two-sided pilot support cannot repair the selected accepted wrongs despite changing thousands of soft values. Does not rule out all phase estimators: the native global phase fit includes target samples, and the local sums are correlated through the time/frequency exciser. No truth in shadow estimate, no retuning, and no shadow admission rule. See [624](rake624-results.md) for actual coherent one-tap provenance.

Reproduce with commands in the freeze. GCC 14.2.0 x86_64, Python 3.12.16, only public synthetic inputs. Logs and raw bytes outside Git. Next advance I12, distinguishing genuine wrong nearest-symbol evidence from DFE feedback using an independently estimated known-probe observation, not a different quality threshold or rerun of 621.

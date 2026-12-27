# 616 — Independent secondary amplitude evolution, no fresh native overwrite gain

**Decision: no candidate or selection change.** Distinct echo attenuation/enhancement alone did not produce a beneficial native changed word in this bounded prospective panel. The nearest/factor-two and all acceptance protections remain. Do not repeat this panel or treat the absence of changed words as evidence the native recovery is unneeded; the 611 retained positive and prior harmful overlaps remain.

Starting at `8974650a70e0c431c4cb91b3f1fbe478c8b6a87b`, three independent seeds 6160101–03 (nominal -10, -12, -13 dB; fractional fixed delay 10.25, 14.25, 12.75 samples, amplitude .85/.80/.75). Each shares payload and additive noise; direct waveform and fractional secondary lag are fixed in **all** signal arms. Relative to stable echo, slow echo magnitude falls to 15% or increases to 165%, one-word raised cosine / one-word hold / one-word return at fixed target interval. Separately rotate the echo's analytic phase up to π/2 with no change to envelope, and pair 6 dB cleaner and noise-only controls. Frozen schedule independent of native results. Source observation only using exact existing 603/607 native provenance, no decoding/policy change.

| Arm | Exact /3 | Complete EOM /3 | Acquired /3 | Native recovery calls | Changed words |
|---|---:|---:|---:|---:|---:|
| Stable | 3 | 3 | 3 | 1 | 0 |
| Cleaner | 3 | 3 | 3 | 0 | 0 |
| Attenuation | 3 | 3 | 3 | 2 | 0 |
| Enhancement | 3 | 3 | 3 | 0 | 0 |
| Phase only | 3 | 3 | 3 | 0 | 0 |
| Noise only | 0 | 0 | 3 | 0 | 0 |

18/18 traces preserve exact native stdout and all non-research stderr; 9/9 physical perturbation pairs have same prior state and changed target hashes. All 15 signal deliveries exact, no paired gain, loss or new wrong and no null EOM. Five first→refined exact repairs (truth measured after decoding); only three calls, all 6160103. Stable block 3 3→0→0 initial/refined/final errors; attenuated block 2 25→0→0 and block 3 0→0→0. All original native candidates rank 0, no overwrite, already exact after ordinary refinement. No independent fresh native changed-to-exact positive, so no score or gate calibration and no claim of broader immunity. These 18 rows represent three seed clusters, not independent population trials.

Next W0: move beyond the repeated benign geometry/fade regime. Freeze a new bounded localized additive interference over a word with stable direct/echo, paired identical-power off-time and noise-only, clean/stable controls, trace actual recovery eligibility and earlier/target/neighbor error provenance. Require a native overwrite that changes wrong-to-exact and independent retention/no-loss before comparing candidate ranking. If no fresh positive, use authorized retained verified evidence or defer this gate hypothesis rather than repeat panels. First advance I13 public-record quality gate audit and C85 framing invariant.

## Reproduction

GCC 14.2.0, Python 3.12.16, NumPy/SciPy installed; Linux x86_64. From fresh public checkout at this report commit:
```sh
o=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B tests/wid0_integrity/atten616.py --root "$PWD" --out "$o"
```
Require 18 rows, above decisions and 9/9 same prior/changed target. Raw generated inputs, traces and binaries stay scratch-only. No live, ARM, independent interoperability or frozen endpoint acceptance test.

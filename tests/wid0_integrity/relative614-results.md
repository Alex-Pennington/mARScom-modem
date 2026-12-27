# 614 — Relative fractional secondary-path lag, fixed direct path

**Decision (December 26, 2026): bounded lag excursion does not reproduce the native incorrect overwrite.** Two new independent seed clusters, same direct path and payload/noise within each cluster, stable fractional echo vs lag-changing echo vs phase-only echo (same center-frequency phase), cleaner and noise null. No candidate selector or receiver-control change.

Prospectively frozen seed parameters in relative614.py: 6140101 at -12 dB, lag 10.25 samples and +1.75 excursion; 6140102 -13 dB, lag 14.25 and -1.75 excursion, echo .72 each. At 9600 Hz sample rate, four-point Lagrange interpolation with zero extension, verified integer 0 delay identity. Raised-cosine lag excursion over first target word, hold one, return over one. Fixed direct-path samples, fixed echo amplitude. Matched phase-only rotating analytic *secondary* path with center frequency 1800 Hz, no group delay change; lag and phase input both bitwise match base before the perturbation. Reuse exact 603 observation build and 607 raw receiver comparison (truth scored afterward, no ranking or gate change).

| Arm | Exact /2 | Complete EOM /2 | Native recovery calls |
|---|---:|---:|---:|
| Base | 2 | 2 | 4 |
| +6 dB cleaner | 2 | 2 | 0 |
| Secondary lag variation | 2 | 2 | 2 |
| Secondary phase only | 2 | 2 | 3 |
| Noise only | 0 | 0 | 0 |

10/10 enabled/disabled inherited trace and output identity. Both lag arms and both phase arms have same prior state and changed target observations (4/4). All eight signal deliveries exact, no paired loss/gain or new wrong/extra EOM; two nulls acquire but deliver no EOM. Nine native recovery invocations, **zero changed words**. Five distinct word observations have first→refined exact repair (8, 24, 26, 27, 20 wrong bits→0, respectively); two of these invoke the alternate recovery and keep the exact refined word, three occur outside native recovery invocation. Relative delay excursion avoids first-pass errors seen in phase and base on second cluster, but no endpoint differences. No genuine independently generated changed-to-exact overwrite. Do not infer broad robustness from two seeds or optimize drift from this panel. 611 retained positive stands; 607/612 harmful/partial overlap stands; no held veto or new candidate.

Next C85 higher-ranked continuation/length semantics: independent protocol-valid continuing-data evidence beyond clean early EOM, paired genuine short and real successor/decoy on fresh controls; no admission by held channel confidence or signed code alone. W0 remains open; return on a distinct target-time geometry hypothesis (e.g. independently varying echo attenuation with bounded delay, direct path stable; freeze weak/strong and known-target controls), not retune 612/614 or use truth to choose a word. Require new beneficial exact overwrite, held non-degrading support, preserved exact/marker/null and frozen gates before ranking. No production changes.

## Reproduce

Linux x86_64 GCC 14.2.0 -O2 -ffp-contract=off, Python 3.12.16, NumPy 2.3.5, SciPy. Use new output directory outside Git.

```sh
python -B tests/wid0_integrity/relative614.py --root . --out /tmp/relative614
# optional --prepared /tmp/benefit607: reuse identical 603 observation build
```

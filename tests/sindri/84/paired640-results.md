# I19 · What an HF retry can and cannot establish

December 27, 2026 · Sindri · Keep [#72](https://github.com/Alex-Pennington/mARScom-modem/issues/72) on hold. This is a check of public aggregate constraints and synthetic scoring semantics. No private captures, decoder replay or Pi validation.

## What changed

[Phase 3](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/54#issuecomment-7990058312) reports 121/121 tasks per target. Exclude smoke and count the 120 inputs × two paths once. Guided delivered 156/240, tied with stock despite +2/−2. False deliveries went from 42 to 41 with one new, hence 40 shared and two removed. On 4800S stress stream the two exact deliveries were retained, while 9 false became 10 out of 12. The new false therefore came from the one previously unsuccessful input. The 2400L fade and 150L stress stream losses are separate, with zero false deliveries in both cells. Aggregate BER cannot identify which output flag or bytes changed. Probe-only delivered 16/240.

[Phase 4](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/59#issuecomment-8008406724) reports 161/161 per architecture, including one accepted x86 replacement. Exclude smoke. Of 320 path observations, stock delivered 173, guarded 174 (+1/−0), guided 177 (+8/−4). Guided reduced false deliveries 113→107 despite two new ones (105 shared, eight removed). One new false and one loss occurred in each 4800S stream cell. Their case overlap is unknown. Guided also lost one 2400L stress/file and one 150L stress/stream delivery. The [comparison](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/ebd871d4e4547fdc0cedf9159c14ae73566d4c7d/workloads/mars-suite/hf-phase4/analyse.py) checks input fingerprints and outcome fields. Matching counts across 966 records including smoke cannot certify identical decoded bytes or error locations. Count each pair once.

## Guarded 4800S fade/file

All 32 stock outputs were false deliveries. Of 25 attempts, 17 reverted and seven inputs never retried. Those 24 outputs must match stock by the verifier. Of eight selections, **one was exact and seven remained false**. Selected outputs must share stock's detected 4800S, success, EOM and byte count. The exact gain therefore repaired a stock substitution at reference length. Of seven BER improvements and zero regressions, six still failed exact delivery. The last selection was BER neutral. Its bytes could have changed.

On the 31 remaining false deliveries, only the seven selected are constrained by that selection rule. Even there, equal length relative to stock permits excess or missing bytes. The scorer charges eight errors per missing byte, ignores excess in BER and requires exact length, bytes, mode and EOM for exactness. Delivery also requires success. Extra bytes, missing EOM and wrong mode each separately produced a false delivery with zero errors in controls. A selected worse payload also passed structural verification. These are scorer possibilities, not observations about specific Pi rows.

| Guarded file vs stock | Implied errors out of 460,800 | Sum of squared per-input savings | Largest single saving | Reported BER difference ±95% half-width |
|---|---:|---:|---:|---:|
| Fade | 540→507 | 309 | 12–16 of 33 | −0.0000716 ±0.0000746 |
| Stress | 3,640→3,617 | 139 | 7–9 of 23 | −0.0000499 ±0.0000498 |

Conditional on nearest rounding, 32 × 14,400 bits, the published t multiplier 2.0395, seven/five positive changes and no regressions. Enumerate attainable sums, sums of squares and maxima only. At least 36% of the primary improvement came from one input, with no basis to identify it as the exact recovery. The primary interval includes zero. Stress gained no deliveries. Extra CPU was about 75% on fade/file. Seven new x86 timing flags occurred on stock-equivalent streaming, with no basis here to assign causality or establish paced capacity.

## Reproduction

Use Python 3.10+ and Git from a modem checkout with both historical objects. The checker verifies both SHA-256 pins before loading either scorer. It writes temporary synthetic TSVs only.

```sh
set -eu
d=$(mktemp -d)
trap 'rm -f "$d/v3.py" "$d/v4.py" && rmdir "$d"' EXIT
git show 38bf8779190171ce34759ff5e82b3993910cbd04:experiments/hf-phase3/verify.py >"$d/v3.py"
git show 0e2ea51229ec8b82153283721a0e6d657eb8f7e3:experiments/hf-phase4/verify.py >"$d/v4.py"
python3 tests/sindri/84/paired640.py "$d/v3.py" "$d/v4.py"
```

[Checker](paired640.py) passed seven classifications × six rows per phase, five selected controls, one unchanged rollback and six expected rejections. [Phase 3 verifier](https://github.com/Alex-Pennington/mARScom-modem/blob/38bf8779190171ce34759ff5e82b3993910cbd04/experiments/hf-phase3/verify.py) and [phase 4 verifier](https://github.com/Alex-Pennington/mARScom-modem/blob/0e2ea51229ec8b82153283721a0e6d657eb8f7e3/experiments/hf-phase4/verify.py) were read at the indicated revisions.

I19 stays open. With verified paired rows, partition the seven selected failures by reference length, excess and overlapping bit errors. For stream losses join success, mode, EOM and bytes to the new false flags. Require exact fallback identity, no new false or lost exact, and the original BER, timing and cost gates on independent evidence. No new receiver candidate.

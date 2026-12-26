# 607 — fresh native WID 0 recovery-control search

**Decision (2026-12-26): no recovery veto or ranking change.** Two bounded disjoint physical stimulus families gave 56/56 identical native output and inherited traces with the 603 observation disabled/enabled. There were three additional native wrong complete 240-bit EOMs, all on locally perturbed synthetic weak waveforms, across two independent seeds. Unlike the exact-refined-to-wrong 602–603 cases, all three had already imperfect refined words. The winning native overwrite made one worse (7 to 25 wrong bits), partially repaired two (28 to 23 and 17 to 14), and repaired none to exact. Across 43 eligible native recovery invocations, 40 did not overwrite, 3 overwrote, 0 changed wrong refined to exact. The desired independent beneficial-overwrite control remains unavailable. Do not generalize a veto from these three wrongs or confuse refinement gains with final recovery gains.

## Frozen stimuli, denominator and controls

Tested public research HEAD `c4a50ac568aba0fa09fe76136182a53b03f655ef`, reusing the exact 603 native observation-only build. No changes to factor two, native timing/eligibility thresholds, RAKE selection, candidate generation, ranking or delivery. The 6070101–6070106 seeds span -8/-10/-12 dB, actual separated paths at lags 10/14 samples with 0.55/0.80/0.85 echo amplitude. Each shares one 240-bit pseudorandom payload and additive-noise draw across baseline, localized direct fade (65% amplitude reduction), positive/negative envelope timing ramps, carrier-phase-only and noise-only null. Keep matched input unchanged through the first two target symbols. The separate 6070201–6070204 family, frozen before its first receive, tests a transient ±135° rotation of only the echo, or 80% echo attrition over the 40-symbol target word, with stable direct path and matched baseline/null. The latter is a different physical perturbation, not a continuation of the first seed search. Known bits and stimulus conditions are used only for post-RX diagnostic scoring. Each seed is a cluster, not independent across arms.

| Stimulus | Exact delivery | Complete EOM | Wrong complete | Prior state & changed target verified vs base |
|---|---:|---:|---:|---:|
| family 1 base | 6/6 | 6/6 | 0 | — |
| direct fade | 3/6 | 4/6 | 1 | 6/6 |
| positive ramp | 5/6 | 6/6 | 1 | 6/6 |
| negative ramp | 5/6 | 6/6 | 1 | 6/6 |
| carrier-only rotation | 6/6 | 6/6 | 0 | 6/6 |
| family 1 null | 0/6 | 0/6 | 0 | — |
| family 2 base | 3/4 | 3/4 | 0 | — |
| echo positive phase | 3/4 | 3/4 | 0 | 3/4 |
| echo negative phase | 3/4 | 3/4 | 0 | 3/4 |
| echo amplitude attrition | 3/4 | 3/4 | 0 | 3/4 |
| family 2 null | 0/4 | 0/4 | 0 | — |

The one weak family-2 base has no retained target trace and none of its three physical twins complete; do not count the three absent state/input comparisons as verified identities. Totals 37/46 exact non-null, 40/46 complete; 10/10 null no EOM, 33/36 measured matched target-state comparisons. Relative to matched physical baselines family 1 has 0 exact gains / 5 losses (3 exact→wrong, 2 exact→no EOM). Family 2 has zero exact gains/losses. These count changes in physical input, not a receiver policy comparison. No instrumentation-induced gain, loss, wrong or false EOM on any of 56 pairs.

## Eligible native overwrites

| Seed/arm | Native q | Measured/physical delay | Prior entry timing | First/refined/final wrong bits | Native full score old→winner | Chronological held old→winner |
|---|---:|---:|---:|---:|---:|---:|
| 6070104 positive ramp | .279909 | 10/10 | +.429859 | 26/7/25 | .085377→.098650 | −.022371→−.029011 |
| 6070106 direct fade | .265039 | 14/14 | +.089830 | 18/28/23 | .099405→.107179 | −.050016→+.001195 |
| 6070106 negative ramp | .298879 | 14/14 | +.089830 | 21/17/14 | .120259→.128662 | −.005758→−.013576 |

All three are second payload word (block 1), final neighboring and all other words exact. All measured alternate timing/RAKE eligibility passed; winners for first two arise outside initial 1,537 ranked candidates (local search), third rank zero. Full-data recovery score improves on each, but actual wrong bits collectively increase 52→62; net hides two partial repairs. Held scores are diagnostic only, selected words depend on full-data search. Relative held preference favors one still-wrong native winner (direct fade); two exact kept-word invocations have negative held score (-.033500 and -.018124). Reject chronological sign or preference alone as a safe discriminator. Fifteen eligible unchanged-word invocations corrected first-pass errors at the *refinement* stage (first>0/refined=final=0), not final overwrite gains. Do not claim independent invocations where matched pre-target histories repeat.

**Open:** native wrong payload despite correct marker remains I02/R04/I03. The archived 585 exact-control subset has one native changed-to-exact 17-bit refined-error repair; use its authorized retained waveform for novel 603 provenance instrumentation only if verified locally (no archive panel rerun). For fresh positive controls next freeze a distinctly different bounded stable slow-fade/noise family near eligibility, with a physical reference and same-seed clean/phase/null arms; do not select on case outcomes or repeatedly search a frozen panel. If no beneficial changes or independent support, defer further ranking until justified; advance I11 actual finite near-degenerate estimate/DFE reachability and C85 separate phase/continuity. Preserve every actual beneficial overwrite and complete exact delivery; no new wrong, loss, false EOM or changed neighbors. No claim about OTA rates, threshold change, CPU/memory or acceptance. No ARM submission because this is not a candidate.

## Reproduce

Linux x86_64, GCC 14.2.0 C++17 -O2 -ffp-contract=off; Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. From a public research branch checkout containing the scripts, run on new output directories:

```sh
python tests/wid0_integrity/benefit607.py --root . --out /tmp/benefit607
python tests/wid0_integrity/path607.py --prepared /tmp/benefit607 --out /tmp/path607
```

Both scripts independently compare native stdout and inherited traces off/on and reconstruct native original and final scores from all three native alignments. Output JSONL has post-RX per-word error counts, measured timing/delay and full/held aggregate scores, no payload bytes or raw candidate identifiers. Keep these receipts and temporary binaries/waveforms outside Git. Expected aggregate counts above; native full-score recomputation tolerance 1e-11. This is bounded observation-only validation, not the frozen pool acceptance panel or a verified DSP breakthrough.

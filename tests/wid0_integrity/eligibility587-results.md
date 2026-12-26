# 587–588 — WID 0 first damage outside recovery eligibility

**Decision:** keep I01/I02/I03 open; reject the simple preceding-history alert and same-loop-state or currently-active RAKE boundary changes as explanations for the first damaged, bypassed block. The active-set energy score shows a small diagnostic structural improvement on disjoint exact controls, but does not fix the targeted false boundary. Preserve factor two, nearest baseline, native recovery and all delivery protections. No candidate codeword was scored, no admission or defaults changed, no new pool run.

## 587: trace attribution and earlier-only falsifier

Starting public data/schema checkpoint [585](provenance585-results.md). On authorized retained trace529 records, recheck audio SHA-256/ready receipt, reference extent, committed final trace and native marker with the exact same reader, not a new delivery panel. 53 records: 16 exact complete, seven wrong complete, 24 non-null no-EOM, six null no-EOM. Same two shared settings strata. Eight final corrupt payload blocks: six pass measured recovery eligibility, two fail it. Six of seven first damaged blocks pass measured screen, one fails.

Measured eligibility mask: low q < .25 (1), q >= .32 (2), alternate family did not win (4), measured delay zero (8). This is a trace screen, not a cached recovery call counter. The two bypasses are distinct:

| Bypass | Failed screen | Initial / refined / final errors across full word | Error transitions among final wrong bits |
|---|---|---:|---|
| Earliest damaged | Alternate family only | 26 / 27 / 27 | 25 persistent, 2 refinement-introduced retained |
| Adjacent later damaged | q >= .32 only | 18 / 26 / 26 | 10 persistent, 16 refinement-introduced retained |

A frozen strictly prior alert: two earlier committed observed words available; last prior q < .32 or no alternate win or zero measured lag or changed lag from previous. Also separately note two earlier words' observable full three-pass agreement (not ground truth). The earliest bypass has both preceding words in agreement, no prior alert. At the identical block index five same-settings exact controls have four agreement histories, **two false flags** among those five. No exact control at that index shares the target's exact failed-mask combination. The later bypass has the alert but preceding agreement fails; at its same index 2/4 exact controls alert, including 1/3 controls with the same mask. Hence alert fails both sensitivity and specificity, and no calibrated same-mask intact comparator for earliest damage. This is retrospective, shared strata, correlated blocks, not a general rate.

For I03, in the two shared strata, refinement worsens 3 wrong-row blocks (2 alerts, one missed); improves 8 exact-row blocks (5 observed histories, 3 missing), of the 5 observed beneficial exact blocks 3 alert. A prior coarse flag therefore cannot be used to bypass refinement: would risk beneficial rescoring. No exact-row block worsens refinement in these strata. The known earlier transfer failures remain open; no repeat of 563 or target-conditional selection.

## 587: isolate the native alternate-family comparison

Source at `6bc027cdec48d6c8347f1b41d702480a908ae13c` (all six receiver header blobs verified against remote). Native alternate maximum is computed before loop update; normal maximum is calculated after PLL and timing update. Hypothesis: this unequal loop state changes the sign of the boundary comparison. Instrument **only** alternate/normal pre/pre and post/post, preserving native mixed decision. Threshold unchanged, no decoder word scoring. Two wrong targets and five unique matching exact archive waveforms (nine exact target-index observations, because four exact controls contribute at both target indexes). Archive identity verified by exact first five receiver fields and payload bytes; on/off reports byte-identical, no private data emitted. Linux x86-64 GCC 14.2.0, -O2 -ffp-contract=off, factor two.

- All 7/7 reports match archive, native alt flag matches all 71 committed block traces; zero pre/pre flips and zero post/post flips.
- Earliest bypass alt/normal magnitude ratio mixed .768022, pre/pre .770467, post/post .773599; timing step zero. Alternate remains below normal.
- Later bypass ratios 1.043186, 1.032324, 1.042686, timing step zero; alternate wins all three, q remains outside the eligibility band.
- All nine matched exact index observations win alternate with all three comparisons.
- Reject unequal-loop-state explanation for this targeted gate miss, though source asymmetry exists. Do not convert the diagnostic to a fix.

## 588: independent matched-state family support over native active fingers

Alternative hypothesis: center-only boundary selection misses support available on *already active* fingers. On pre-update state, compare max squared center correlation, sum of active-finger energy (no new active fingers), and prior-channel coherent sum. Compare the two code families only, no word/rival re-encoding. Freeze both terminal and penultimate positions and families; both assumed known from block encoding convention and correct decoded extent, not an independent per-symbol waveform timing truth. Five distinct retained exact waveform controls selected in deterministic settings-diverse order, **disjoint from the seven 587 waveforms**; reuse only the two targets. This is a newly disjoint evidence comparison, not newly generated waveforms. All 7/7 reports independently match retained archive, paired instrumentation off/on identical.

| Control positions (correlated within 5 waveforms) | Center correct | Active energy correct | Energy gains/losses | Prior coherent correct | Coherent gains/losses |
|---|---:|---:|---:|---:|---:|
| Terminal alternate (29) | 26 | 27 | 1 / 0 | 25 | 1 / 2 |
| Penultimate normal (29) | 25 | 27 | 2 / 0 | 26 | 2 / 1 |
| Total (58) | 51 | 54 | 3 / 0 | 51 | 3 / 3 |

23/29 positions of each type have multiple active fingers. Target earliest bypass has **only one active finger**, so all three terminal scores give alternate/normal energy ratio .593620. Earlier penultimate ratio .993849 (same). It is not rescued. Later bypass has two active fingers and alternate wins at terminal under all three; energy increases ratio 1.065692→2.434864 but never changes failed q band. The small control-only structural gain is not a fix, a receiver gain, or statistical acceptance. Reject active-set energy as a complete solution to the targeted miss; coherent ablation loses exact-control structural classifications. No alternate-family rule change.

**Next W0:** I01 earliest wrong first damage occurs after apparently healthy earlier native history, at actual alternate-family loss with only one native active finger despite a nonzero measured delay. Inspect per-finger prior power, threshold eligibility and known earlier boundary-family evidence at predicted delay before this word; compare on disjoint earlier-known exact controls and independently paired missing/weak path controls. Do not lower factor two, turn inactive fingers on or score target codewords. Distinguish inactive supporting finger from genuinely absent/uncalibrated path. If unable to verify support or held control loses, retain blocker and advance I02/I03 (same evidence observed 37 refinement-introduced retained bits, 46 final-introduced/reintroduced). Preserve marker, bytes and all paired controls; no global guard changes. Alternate C85 after bounded W0.

## Reproduction

Requires a local authorized private trace529-format archive; no private input, case identifiers, payloads, audio, hashes, paths or raw logs included. Python 3.12.16, NumPy 2.3.5, GCC 14.2.0 on native Linux x86-64. Source is copied into a fresh output dir; no modified production files. Predicate/format self-test passed. A first diagnostic compile for 588 failed type mismatch on vector vs array; corrected with pointer-to-const data, no run/evidence before correction. Test implementation and results below use the corrected source.

```sh
python3 -B tests/wid0_integrity/eligibility587.py --self-test
python3 -B tests/wid0_integrity/eligibility587.py /path/to/authorized/archive
python3 -B tests/wid0_integrity/boundary587.py --root . --archive /path/to/authorized/archive --out /tmp/boundary587
python3 -B tests/wid0_integrity/rake588.py --root . --archive /path/to/authorized/archive --out /tmp/rake588
```

The 7+7 waveforms include two reused targets, 12 distinct total; 28 native invocations (one off and one on per waveform per test). The reader rechecks retained receipts separately. No new large panel, held-out deployment result, CPU/memory claim, independent transmitter or acceptance result. Cannot publish a public breakthrough dependent on private archive.

# WID 0 SHORT candidate attribution • December 22, 2026

## Six original wrong deliveries

Stock factor 2, 9600 Hz synthetic filtered Moderate at −3 dB. The first three rows use −75 Hz/−20 ppm, the rest +75 Hz/+20 ppm. Errors cover complete 40-bit blocks indexed from zero. All six final EOM positions matched. Instrumented delivery matched ordinary scratch/b2 output byte for byte.

| Seed | Block | First → refined → final errors | Recovery decision |
|---|---:|---|---|
| 4610008 | 0 | 16 → 22 → 22 | No measured secondary delay |
| 4610008 | 1 | 29 → 19 → 19 | Alternate boundary test failed |
| 4610019 | 0 | 19 → 21 → 21 | Quality 0.33545 above 0.32 gate |
| 4610061 | 1 | 23 → 22 → 29 | True path absent |
| 4610029 | 4 | 20 → 21 → 22 | True path absent |
| 4610030 | 1 | 21 → 26 → 26 | No measured secondary delay |
| 4610044 | 1 | 21 → 13 → 13 | No measured secondary delay |
| 4610044 | 6 | 14 → 20 → 20 | Alternate boundary test failed |

**No correct path was discarded in these eight corrupt blocks.** Six bypassed waveform recovery. For the other two, neither the 64 × 24 enumerated candidates nor the supplied refined candidate contained the transmitted word. The nearest initial candidates differed by 7 and 9 bits, respectively. Among the eight parents used for local search the minima were 10 and 18. A two-bit search could not reach truth. In a separate diagnostic evaluation the true word scored 0.153634 vs 0.143680 and 0.122274 vs 0.105382 for the selected winners. Truth was never added to a scored list.

## Expanded search

Add a second set of trellis candidates from symbol-local complex two-path least-squares fits. Keep the existing whole-block score, deduplicate identical parents before the eight-parent search and keep the original invocation gates. No truth input. The combined change does not isolate deduplication separately. Seed 4610061 changed from 29 errors to exact, with truth now ranked first. Seed 4610029 went from 22 to 21 errors and truth remained absent. The other four outcomes were unchanged.

[Independent protocol](fit_validation.py) · 48 fresh seeds 4620001–4620048, three conditions, 144 paired deliveries.

| SNR, Hz, ppm | Stock exact / wrong / missing | Expanded exact / wrong / missing |
|---|---|---|
| −3, −75, −20 | 29 / 7 / 12 | 30 / 6 / 12 |
| −3, +75, +20 | 28 / 4 / 16 | 28 / 4 / 16 |
| +8, 0, 0 | 47 / 1 / 0 | 47 / 1 / 0 |

**Do not advance.** One gain, zero exact losses and no new wrong, below the two-seed requirement. At −3 dB the exact change was +1.04 percentage points, paired 95% seed bootstrap interval 0 to +3.125 (10,000 draws). In seed 4620012 block 6 the added list supplied the previously absent truth at rank 1, correcting 26 errors. Both arms retained a high-SNR failure on seed 4620031. Blocks 2 and 3 started correct but refinement introduced 17 and 18 errors, with no recovery call.

## New example of a correct path discarded

In the same holdout, 4620028 at −75 Hz/−20 ppm had **correct initial and refined decisions** in block 9. The correct word was generated and ranked 77th before local expansion (224th in the expanded list). Its score 0.070499 lost to 0.084230. The final block contained 25 errors. Treat this example as development for the next experiment.

## Protection test

[Three-path protection](protect_path.py) retains the refined block when initial, refined and closed-path decisions on original observations all agree. Stock search otherwise. This fixed seed 4620028 separately. **Reject advancement.** Across 96 disjoint paired cases using 4630001–4630048 the rule never changed a delivery class. Both arms had 23 exact, 2 wrong, 23 missing at negative offsets, 13/1/10 at positive offsets, and 23/1/0 at +8 dB. The latter two cells used the first 24 seeds. A status match does not guarantee bitwise identity. No combined treatment was tested. Keep the default unchanged.

## Reproduction and next steps

From the existing generation directory with scratch binaries and position_replication.jsonl, run candidate_trace.py, fit_candidates.py, fit_validation.py, fit_attribution.py and protect_path.py via Python 3. Use new output paths for repeat work. For confirmation traces call candidate_trace.trace on each fit_validation.jsonl record with a W-prefixed stock outcome. Use fit_attribution.inspect(4620012,-75) and inspect(4620028,-75) to check ranking and binary parity. The diagnostic reference packs transmitted bit (j+6) mod 40 into position j. SEARCH prints list hits, initial rank (0 if absent), minimum distances across all and top eight, truth and winner scores, and delay in samples. Destination files stay outside Git.

- fit_validation.jsonl SHA-256 d4f94d6c88246fd5c5069ed56f8f125a2aad33fbdb67896a2b4cde880ce3588a
- protect.jsonl SHA-256 80ac1ad905151c6e1b7ac45c2c5cb3b4822c21668c68583f83189831d5ca46f4

Next distinguish missed secondary paths from genuine single-path conditions in the three no-delay blocks. Use offline delay profiles and matched null/single-path controls before testing any alternate admission criterion. Results here are local synthetic SHORT only. Issue #34 is a separate earlier replay.
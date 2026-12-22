# Position of wrong WID 0 training symbols • December 22, 2026

## Diagnostic intervention

For each target symbol i in a 40-symbol SHORT block, keep the original factor 2 mask, tracking, initial path, decoder and recovery. Replace only the re-encoded training labels at the indicated distances |j−i| with generated truth. No target trains itself. A position is relative to the target and can fall in different bands for other targets. These oracle interventions are for diagnosis only.

The selected group comprised all 14 wrong factor 2 deliveries from the previous 458 and 459 panels, the first unused exact control per failure in the same panel and cell, and exact case 4570002. The groups include repeated seeds. Counts below are delivery transitions on these examples, not prevalence estimates.

| Corrected distances | Interior share of triangular weight | Wrong to exact / 14 | Exact to wrong / 15 |
|---|---:|---:|---:|
| 1–2 | 41.7% | 3 | 0 |
| 3–4 | 30.6% | 4 | 0 |
| 5–6 | 19.4% | 1 | 0 |
| 7–8 | 8.3% | 2 | 1 |
| All | 100% | 6 | 0 |

Weight is 9 minus distance, normalized over available neighbours. At target index 3 the four sums are 30/17/7/3 versus 30/22/14/6 in the interior. The three-to-four band recovered four cases from three different seeds. No monotonic distance law follows. At seed 4590005, zero offset, correcting 3–4 alone removed all seven errors, while correcting all neighbours produced 24. At 4590001 correcting 7–8 alone introduced 28 errors. Thus correction effects can interact through the complex gain, decoder and recovery. A final decision cannot isolate which stage amplified the disturbance. Eight of fourteen failures survived even perfect training labels.

## Fresh SHORT screen

The [frozen screen](position_confirm.py) used seeds 4600001–4600048, filtered Moderate at −3 dB with zero and both signed 75 Hz/20 ppm offset pairs, plus +8 dB zero offset. Each seed appears in all four cells. Receiver-only build excludes truth injection. Arm 9 scales weights by 0.25 when the first and closed paths disagree on the training dibit. Arm 2 restricts this to distances 3–4. Arm 6 caps weights at five.

| Arm | Exact | Wrong EOM | Missing | Exact gains / losses |
|---|---:|---:|---:|---:|
| Stock | 126 | 9 | 57 | — |
| All conflicts | 127 | 8 | 57 | 2 / 1 |
| Conflicts 3–4 only | 128 | 7 | 57 | 2 / 0 |
| Cap at five | 124 | 10 | 58 | 1 / 3 |

Reject all-conflict weighting and the cap. For 4600038 all-conflict weighting fixed 19 corrupt bits at zero offset but introduced 11 errors on a correct message at positive offsets. The cap also lost a high-SNR control. The restricted 3–4 variant alone met the pilot criteria. It rescued seeds 4600001 and 4600012 at −75 Hz/−20 ppm. Pooled exact change +1.04 percentage points (95% paired cluster bootstrap interval 0 to +2.60, 10,000 draws, RNG 4600999). This was an exploratory arm and its two gains occurred in one condition. Among already-wrong outputs the same rule increased errors from 19 to 28 in 4600038 at zero offset. Exact delivery alone misses this cost.

## Replication design

[Independent protocol](position_replication.py) fixed 64 new seeds 4610001–4610064 before launch. Compare stock versus arm 2 alone. Primary −3 dB at −75 Hz/−20 ppm, controls −3 dB at +75 Hz/+20 ppm and +8 dB zero offset. Require at least two primary gains, no paired exact losses and no newly wrong report in any cell. Do not pool the selected discovery panel with replication.

## Decision

**Do not advance the 3–4 rule.** All 192 replication cases retained the same delivery class. Both arms had 41 exact, three wrong and 20 missing at negative offsets, 39 exact, three wrong and 22 missing at positive offsets, and 64 exact at +8 dB. The combined result was 144 exact, six wrong, 42 missing. The primary had zero gains against a requirement of two. Negative-offset case 4610008 worsened from 41 to 44 differing payload bits. Identical classifications do not imply identical bytes. No defaults changed.

The two earlier rescues had different diagnostic signatures. At 4600001 correcting any one band alone repaired the message. At 4600012 only the 3–4 band among individual corrections restored delivery. Next examine the six wrong replication cases using fixed pre-recovery and post-recovery traces, especially whether the loss occurs before or after the decoder selects a candidate. Do not select further lag weights on these validation seeds.

## Reproduction

Use the generation directory under tests/wid0_integrity instructions. Run rescore.py, path_panel.py and confirm_closed.py to create the prerequisite build and selection records, or reuse verified completed outputs. Run position.py for diagnostics, then position_confirm.py and position_replication.py in order. Use fresh output filenames. Diagnostic arm numbers 1–4 select successive distance bands and 5 corrects all. Receiver-only arm 2 is a separate compile without labels. Confirm output order 0/9/2/6 and replication order 0/2. Standalone stock delivery status checked on changed outputs and one seed per cell. Local x86_64, no pool results used. Output SHA-256 values:

- position_confirm.jsonl f83ae09048d557f1146df4e7a5aefdebfa6ee32aa05d242d847a7dc18ca95a64
- position_replication.jsonl 2dc3c46030f161e1c8189562dbf2c0eb6f0fecbd097becff731868501d194cfa

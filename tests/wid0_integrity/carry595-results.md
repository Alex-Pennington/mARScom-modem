# 595–596 — Adjacent WID 0 corruption: loop-state carry and timing sensitivity

2026-12-26 · P0 I02 · Bounded offline trace and public synthetic state intervention. No production source, defaults, admission, or disputed target-word score changed.

## Question and predeclared test

Determine whether a wrong decoded word is fed back into the next word (as opposed to continuous decision-directed channel/PLL/timing state). Trace native h, residual frequency wr, timing tau, complex RAKE gains and powers at block entry, after observations, and after first/refined/recovered codeword selection. Verify equality across the hard-decoding/repair step and next word entry, excluding separately tracked delay-cache and pending metadata. Verify archive output and all three native word states against retained receipts. Freeze an earlier-only warning on the last 8 symbols of preceding word: median absolute phase innovation >= pi/3 or timing span >= .5 chip. Require every observed adjacent wrongful transition flagged and no exact pair flagged. No alternative candidate calculation on disputed archive target words.

Paired synthetic experiment: same 240-bit payload, direct waveform and white-noise draw, delayed path .55 at +10 samples, raw unfiltered noise power +3 dB over active direct waveform. Seeds 5950101/5950102. Perturb only earlier word symbols 28–37 (128 audio samples per symbol): fade amplitude .08 or sign inversion, ending 256 samples before next word. At second-word entry require identical fixed-offset native baseband hash over full fingerprint including RAKE guard. Transplant undisturbed pair's continuous state into modified input at second-word entry only, with observed native preamble acquisition coordinates and empty pending, never change committed earlier bits/delay cache/endpoint guards. This is a controlled oracle diagnostic using separate known input-draw evidence, far from a deployable reset policy. Require no loss on known second word. Null controls unmodified.

## Retained diagnostic

One wrong complete waveform with adjacent damaged blocks and all four matched exact-complete waveforms at same block pair (5 unique waveforms; deliberately enriched, not a rate). All five native outputs byte-identical to archive and trace off/on; all three decoded-word stages for 10/10 block observations match archive. Continuous state exactly unchanged after all decoding/recovery stages and exactly carried across every observed subsequent boundary. Source proves no direct feedback of the decoded/refined word into those loop states; adaptive *symbol hypotheses* remain a distinct path.

| Metric | Wrong pair (1) | Exact pair (4), range |
|---|---:|---:|
| Previous tail median phase innovation (rad) | 1.09375 | .16408–1.29536 |
| Previous tail timing span (chip) | .09272 | .02341–.07143 |
| Previous tail warning | 1/1 | 1/4 |
| Next entry timing (chip, signed) | 1.07673 | -.62247–.07587 |
| Next head median phase innovation (rad) | 1.83666 | .09725–.49657 |
| Next head mean active extra fingers | 0 | 1.5–3 |
| Current tail warning | 1/1 | 0/4 |

Reject the previous-only warning for lack of specificity. Current word has anomalous native timing/phase and inactive early secondary fingers, but current channel also changes; observation does not distinguish causal carry-in from fresh adverse channel. No private identities, raw states, samples or bitwords published.

## Fresh paired causal controls

All 6 non-null native results exact; 2 null acquire without EOM; all 8 output reports identical trace off/on. All four altered earlier-waveform twins reach second word with equal fixed-coordinate native input and changed carry state. Both faded prior words flag even though exact; neither phase-flip or undisturbed prior flags. All 4 paired transplant arms preserve prior word errors (zero), native and oracle second word errors zero in every first/refined/final pass, same full exact delivery. The warning and natural mild carry perturbation therefore do not show a causal loss. The transplant is not a receiver policy.

## 596 — isolated timing/gain-phase state sensitivity, independent seeds

To differentiate large residual timing from phase-only carry without tuning the warning, predeclare a single-coordinate fault at second-word entry (same full input and prior word state, no codeword change), +/- one native chip interval in tau, or +/- pi/2 in h and complex RAKE gain phase (powers/frequency/timing otherwise unchanged). Separate public seeds 5960101/0103 at raw -6 dB and 5960102/0104 at raw -12 dB, same direct/+10-sample .55 echo/noise per seed. These artificial state interventions are deliberately adverse, not edits to normal waveform or policies. All 16 fault arms have exactly matched pre-intervention entry vector, fixed-coordinate input hash and prior decoded word as their paired baseline; 4/4 baseline exact, 4/4 null no EOM.

| Fault arm | Exact at -6 dB (2) | Exact at -12 dB (2) | Paired exact losses across 4 | Wrong EOM |
|---|---:|---:|---:|---:|
| Baseline | 2 | 2 | — | 0 |
| +1 chip timing | 2 | 0 | 2 | 0 |
| -1 chip timing | 2 | 0 | 2 | 0 |
| +pi/2 gain phase | 2 | 2 | 0 | 0 |
| -pi/2 gain phase | 2 | 2 | 0 | 0 |

In all four weak timing faults the second word is wrong in actual native first and refined pass (final 18/25 and 23/23 errors), and subsequent word not observed (no EOM): losses, **not** new wrong deliveries. Weak undisturbed 5960104 starts with 19 errors in that second word but refinement corrects all; gain-phase faults preserve same result. Under tested two strong seeds all faults remain exact. These are four correlated stress pairs at two weak seeds, not a population rate. Isolated large timing carry can cause localized non-delivery under weak channel; phase-only faults did not. This does not establish the cause of the archived adjacent wrong **EOM** result. No naturally rendered new wrong case or accepted corrective policy.

## Decision

I02 remains open: exclude direct hard-word feedback, reject current tail-warning and prior-disturbance sufficiency. Independent timing-state sensitivity now demonstrated, but normal-waveform/true endpoint wrong mechanism not yet proven. Next W0: at same native observation state audit actual timing-curvature/innovation against independently known preceding transitions, including disjoint waveform-rendered fractional drift/step and phase-only controls; only after independent no-degradation calibration consider a target-time evidence path. Do not apply an oracle reset, force-recovery, joint codeword scores, threshold or factor change. Keep nearest/factor-two, all paired exact and noise protections. Next ranked C85 line still P0.

## Reproduction

Source pinned: public research HEAD 39e79a5d0ff1d687a279a5881a5f98156cd6d70e, same verified native headers as 593. Linux x86_64, g++ 14.2 C++17 -O2 -ffp-contract=off, Python 3.12.16, NumPy 2.3.5. From repository root with public prerequisites:

```sh
python tests/wid0_integrity/carry595.py --root . --out /tmp/w595 --phase fresh
python tests/wid0_integrity/carry595.py --root . --out /tmp/w595 --phase stress
# Authorized verified retained archive only
python tests/wid0_integrity/carry595.py --root . --out /tmp/w595 --phase archive --archive /path/to/authorized/archive
```

595 archive/fresh executed before adding the separate env-gated stress path; 596 freshly compiled the final source. Raw data kept local. This is source/diagnostic reproduction, not independent public acceptance of private archive, ARM64, interoperability/live, or frozen endpoint study.

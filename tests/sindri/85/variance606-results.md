# 606 — skipped DFE segment variance is omitted from frame accounting

**Decision (2026-12-26): confirmed conditional arithmetic defect in the actual Appendix C second-pass equalizer; no natural occurrence or delivered-payload effect established.** Preserve I11 as an open integrity risk. The earlier 591 natural trace had zero design failures in 5,400 attempts. This is a fault-path unit diagnostic, not a candidate for deployment or evidence of a modem gain.

The source under test is research branch commit `4d2c0b3202c052625c86aa40a58f727aa9d6841e`, `third_party/m110b-appc/src/appc_rx.cpp` blob `71c54830386966ff831dd3eca489ea63a3ae5b84`, SHA256 `da92e3de3421a7281785d10d409d6189f8c1918789b59724783be783587a9c4d`. The script copies this actual source into a temporary translation unit and calls its native `SecondPass::equalize(0)`; no receiver source in Git is changed. The same native DFE design executes first in both arms. The test then forces design failure only at designated segments. Native failure behavior skips the segment, leaving each of the 32 per-symbol variances initialized to 1, without incrementing the frame accumulator. The accounting-only comparison adds the number of skipped symbols (32) to the frame sum before continuing. Both arms otherwise execute the same path.

Six deterministic matched input/CIR groups: single tap or added 0.35+j0.15 tap four samples later; three noise-variance settings (.02, .3, 1.0). For each, masks 0, 1, 8, 128, 129, 85, 255 cover none, first, middle, last, two nonadjacent, alternating four and all eight segments. Each pair has identical input, native design calculation and forced fault locations. No training or test leakage from prior decoder panels; synthetic unit vectors are deliberately not over-the-air waveforms.

| Check | Result |
|---|---:|
| Matched fault/no-fault pairs | 42/42 |
| No-fault frame variance and lost-flag identity | 6/6 |
| Exact same per-symbol y, decisions and s2 in both arms | 42/42 |
| Skipped y/dec unchanged from pass A; s2=1 | All forced skipped symbols |
| Native variance understatement exactly skipped_count/256 | 42/42, tolerance 1e-6 |
| Corrected mean vs mean stored per-symbol s2 | max abs 7.97e-9 |
| Native not-lost to accounting-only lost | 12/42 (0/6 no fault; 12/36 forced failure) |
| Opposite flip | 0/42 |
| All eight segments fail | 6/6 native sigma2=0, lost=false; corrected sigma2=1, lost=true |

A single failed 32-symbol segment understates frame variance by 0.125; four by 0.5. This is **conditional** evidence: injected design failure verifies mechanism and lost threshold consequences, not frequency, live recovery or proof that these cases occurred in the seven #85 failures. It does not validate using 1 as the correct physical variance for a skipped first-pass symbol, whether skipped feedback should populate hat, or whether changing lost affects later decoder/training behavior appropriately. No full acceptance panel, no raw data in Git, no guard changes, no breakthrough claim. Preserve 49 probe-assisted, 25 direct, 21 stock primary identities, all clean/false-EOM and interoperability protections.

**Next falsifiable I11 test**: use real `estimate_cir` and `design_dfe` on valid finite and bounded near-degenerate physical input/CIRs (no injected failure), instrument the exact `solve_hpd` rejection and propagation into next `estimate`/block confidence; separate naturally reachable failure from invalid numerical states. If unavailable, retain conditional bug and do not force a production change. Compare fallback first-pass variance against nominal 1, preserve skipped-symbol output and exact no-fault equivalence. Priority also returns to observed WID0 I02/R04 harmful native overwrites: independent fresh beneficial changed-to-exact overwrite controls, then fixed target-state history/geometry without changing ranking or admitting cases.

## Reproduce

Linux x86_64, g++ 14.2.0, C++17 -O2, Python 3.12.16. From the public research branch root containing this script:

```sh
python tests/sindri/85/variance606.py --root . --out /tmp/variance606-fresh
```

The output directory must not exist. Expected final line: `PASS 42 nofault 6 false_not_lost 12 reverse 0 max_float_rounding 7.97007227e-09` (rounding margin <=1e-6; exact paired vectors required). Row columns: multipath flag, variance, failure mask, native frame variance, mean stored symbol variances, accounting-only variance, native and accounting-only lost flags. The script checks actual fault mask, all arithmetic and bit-exact symbol/decision/s2 comparisons. Only the generated temporary unit is changed.

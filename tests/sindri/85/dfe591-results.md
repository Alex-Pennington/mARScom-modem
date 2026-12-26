# 591 — B equalizer success and variance accounting

**Decision:** reject failed/omitted DFE segments or skipped endpoint CIR estimates as the explanation for the two selected exact soft-only rejects. All 5,400 segment designs on actual B block observations succeed. **Preliminary new baseline truncation:** normal 5910301 longer twin reports clean 400/8,504 first bits, on both instrumentation arms; native selected A marker at same position as B. Bounded replay reaches 8,504 but selected A has 18 wrong bits, fails SNR+soft and A/B agreement. No new receiver regression, no softened guard. Ten tracked residuals (nine wrong first and one veto).

## Frozen diagnostic

Follow [589](spatial589-results.md); all 14 App C source blobs and diagnostic helper blobs verified against remote checkpoint bccdeb0023eed2f10c940b4f01cce770880622bc. Instrument each of three SecondPass iterations in the frame objects actually used by native B decode, not a separate equalizer. Record frame-level skip (CIR endpoint not ok, slipped frame), borrowed prior CIR, per-32-symbol DFE design status, skipped symbols, interpolated input noise variance, native sigma2 and effective per-symbol s2 mean. Assert actual B soft-disagreement spatial sums exactly reproduce native B (589); trace prior-to-held known probe support separately. Assert on every non-skipped frame:

    mean(per-symbol float s2) - native frame sigma2
      = skipped_symbols / 256 (within float roundoff)

Because failed design skips the segment with s2 initialized to 1 and no contribution to s2sum, actual segment failure would undercount whole-frame variance by 0.125 per 32-symbol segment. It could inflate the frame-based reported SNR/lost flag without the same change to per-symbol LLRs. This is a conditional source-level accounting risk, not an observed cause or evidence for adjusting quality. Entire-frame skip retains previous equalizer output and variance.

| Coverage | B block observations | Stage-frame observations | Segment attempts | Failed, whole-frame skips, borrowed prior |
|---|---:|---:|---:|---:|
| Selected replays and true-short twins | 14 | 378 | 3,024 | 0 / 0 / 0 |
| Four fresh disjoint twin groups | 11 | 297 | 2,376 | 0 / 0 / 0 |
| Total | 25 | 675 | 5,400 | 0 / 0 / 0 |

Correlated frame/segment observations, not 5,400 independent cases. All non-CPU targeted six receiver rows match 589; all eight fresh paired rows identical off/on. Max native-vs-float-effective mean difference 9.76e-9. In the exact soft-only rejected B1 target frames:

| Seed | Frame (1-index) | Soft bad mass | Held earlier probe | Native sigma2 stage 1 / 2 / 3 |
|---|---:|---:|---:|---|
| 5840301 | 8 | 72.10% | .663 | .18972 / .09610 / .06263 |
| 5840301 | 9 | 27.90% | .659 | .17722 / .08422 / .04806 |
| 5860101 | 3 | 82.83% | .440 | .12767 / .07681 / .06527 |
| 5860101 | 4 | 17.17% | .261 | .07883 / .04152 / .03576 |

All eight segment designs per frame succeed at every stage. 5821101 clean exact B1 still has zero disagreement, no fallback, and independent A/B disagreement. 5840301 true-short soft rejection likewise not due to fallback. Reject attribution, including contrary probe support results from 589. Falling predicted variance is not itself proof of better actual payload quality.

## Fresh controls and new normal residual (preliminary)

Seeds 5910001/5910101/5910201/5910301, 36/30 dB Poor/AWGN, same-mode/decoy/null/mixed twins. Each arm: 4/8 first exact (3 clean), 1/8 wrong clean first, 3/8 next exact. No new wrong, lost or added report caused by instrumentation. Newly found 5910301 ordinary short 400-bit true first and 512-bit next both exact clean; longer paired normal 30 dB Poor, quiet64 embedded marker, expected first 8,504 bits: selected A clean first 400 bits and no following. A and B both end at bit 400, but native A clean raw/soft 0, B raw .07129, soft .008048, SNR 14.90 vs 17 dB limit. Native replay reads both A/B EOM at 8,504; selected A has 18 wrong bits, native selected A block 1 (zero-index) SNR 7.49 dB and soft .002458 (limits 17 and .00015). B block 0 fails raw/SNR/soft; B block 1 passes all gates individually (soft .00004749). Replay also fails independent full A/B agreement (EXT584 reason 130 = 2 + 128). Do not treat improved extent as payload correction. The new baseline failure is common to both diagnostic arms; it is *not* a regression caused by them. No altered admission.

Next C85: trace the actual A/B full-block error attribution and truth-side LLR signs/mass across each successful B iteration on 5910301 and the previously exact soft-only replays before any alternative; compare disjoint ordinary/long twins. Synthetic truth solely after the receiver, never train or decide from it. Does decision-directed re-estimation concentrate or introduce errors in different physical frames despite a falling predicted variance? Preserve all 49 current probe-assisted primary, 25 direct and 21 stock exact identities and all guard protections. Keep conditional failed-segment accounting as open source-level risk awaiting actual failure or a separately controlled fault-path unit test, not a current fix.

## Reproduction

Linux x86-64 GCC 14.2.0 -O3 C++17, Python 3.12+; public deterministic fixtures. Run in fresh output dir:

    python3 -B tests/sindri/85/dfe591.py --root . --out /tmp/dfe591 --phase run
    python3 -B tests/sindri/85/dfe591.py --root . --out /tmp/dfe591 --phase summarize

Optional --baseline points to prior 589 output for six-row verification. No raw logs, binaries or input data committed. No independent transmitter, ARM64, live/interoperability, cost or full frozen 49 acceptance. No verified breakthrough.

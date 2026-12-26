# 586 — native clean predicate attribution, appended two-burst residual

**Decision:** C85 remains open; retain every native quality and independent agreement guard. No change to admission or delivery; no candidate score or breakthrough. A/B lower raw-error selection is not the proximate cause of the two soft-rejected, exact extended replays below: neither alternate is natively quality-eligible. The original short wrong words can themselves have zero raw and soft errors. Do not raise the soft limit on the basis of truth.

## Hypothesis and bounded check

At public base `50fccbe0594802ce677b53fcd30f9077a69c7ea1`, instrument each native quality predicate before selection and for the selected pass, independently assert its mask equals native clean. A hypothesized alternative of selecting a clean A instead of an unclean B under full A/B agreement would require A to satisfy every native block-quality predicate, matching complete payload and EOM, shared probe and geometry guards. A successful alternative is not inferred from a matching endpoint. No policy implementation. Trace-only diagnostic compiled on Linux x86-64 with g++ C++17 -O3; two known targets, two genuine-short paired twins and six disjoint synthetic generator groups (12 waveform cases, paired audit disabled/enabled; six seeds, not 24 independent cases). No large panel or private input.

| Target long waveform | Original delivered / true bits | Original clean | Replay exact / clean | Native mask | Independent wrapper blocker |
|---|---:|---|---|---|---|
| 5821101 (mixed successor) | 6864 / 7432 | yes | yes / yes | 0 | A/B complete agreement (128) |
| 5840301 (decoy/null successor) | 216 / 7784 | yes | yes / no | 8 | native quality (2) |
| 5860101 (new same-mode successor) | 304 / 8496 | yes | yes / no | 8 | native quality + A/B complete agreement (130) |

For the new case, the paired genuine-short ordinary waveform is exact and clean with both bursts exact. The existing baseline already incorrectly accepts the short word on the longer twin; the diagnostic does not cause the wrong. Both old targets' outcomes match retained 584 rows excluding CPU. The replay candidate truth is scored solely in the harness; none is promoted. The original 5821101, 5840301 and 5860101 earlier-marker selected block has raw and soft disagreement 0. On 5821101 the replay B is clean in both blocks, whereas A fails raw/SNR/soft on block 0 and SNR/soft on block 1. On 5840301 replay B block 1 raw 0.004665799, SNR 17.794092 dB, soft 0.0001753124 > 0.00015; A block 1 raw 0.066189236, SNR 7.031331, soft 0.0015739523. On 5860101 replay B block 1 raw 0.007921007, SNR 18.993946, soft 0.0004018583; A both blocks fail multiple quality tests. All three selected replays have no probe-sign errors, no erasure, EOM seen. Native and wrapper predicates are distinct. For 5840301 wrapper agreement actually passes while native soft does not; for 5860101 both fail.

## Disjoint instrumentation controls

Six fresh seeds 5860001 through 5860501 (step 100), frozen AWGN/Poor, mixed/same/decoy/null, 36/30 dB. All 12 paired receiver rows match exactly except CPU; 5/12 first exact and clean, 1/12 wrong clean first, 5/12 second exact (descriptive, enriched; not a rate estimate). Native instrument asserts every gate. No fresh failed 6400S selected gate has a complete pre-selection A passing every block-quality predicate where all shared gates pass and the trace could supply a safe alternative: for the two cases whose A passes every quality predicate, the selected nonclean issue is no EOM (mask 16); on fresh quality-only replay rejection A fails other quality predicates. Therefore clean-alternate selection does not explain or solve these observations. Do not bypass A/B agreement, softness or probe-sign gates. Existing 49 primary probe recoveries were not rerun locally; no claimed preservation beyond policy-identity check here.

Next C85: retain new same-mode residual as separate evidence of the same earlier-marker mechanism. Attribute the selected B soft disagreement spatially (coded positions, frame-level known probe support, separation of block 0 and 1) on these targets before any new hypothesis; compare against a genuine-short and wrong clean control, freeze disjoint test before proposing any change. Differentiate continuation with credible *independent* evidence from decoder-self agreement. If no independent support is available, defer rather than relaxing. W0 alternate next as separately ranked I01 no-eligibility provenance.

## Reproduction

Fresh public clone checkout of the commit containing this file, no private inputs; Python 3.12+, g++ C++17, usual build tools. The nested helper copies only into the output directory. Commands:

```sh
python3 -B tests/sindri/85/quality586.py --root . --out /tmp/quality586 --phase audit
python3 -B tests/sindri/85/quality586.py --root . --out /tmp/quality586 --phase controls
python3 -B tests/sindri/85/quality586.py --root . --out /tmp/quality586 --phase summarize
```

Optional `--baseline` for prior 584 audit output verifies non-CPU target identity. Summarize asserts paired control row identity. Mask: raw 1, SNR 2, erasure 4, soft 8, no EOM 16, no blocks 32, probe signs 64. Reproduction expected values above; architecture-specific floating point differs; exact payload/truth and mask outcomes should match for this x86 comparator. No acceptance, regression or full interoperability panel run; not a public breakthrough kit. Raw traces not in Git.

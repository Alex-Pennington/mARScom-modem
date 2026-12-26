# 600 — pass-A native DD error provenance, preliminary integrity evidence

**Decision (2026-12-26):** Prior-probe loss and actual DD reliability identify many wrong-hard symbols, but classification is not reliable on independent weak seed groups, and wrong-hard leakage occurs during active adaptation even with good preceding probes. No confidence change. One new baseline wrong clean first, 6000201 (1368/8176 bits), raises the separate research residual count to 15 (14 wrong + 1 veto); original seven frozen cases separate. Trace-only, not a receiver regression or breakthrough.

## Test

Targeted 5910301, 5970101/0201, 5980101/0201 and their existing synthetic short twins; three newly disjoint twin groups 6000001 AWGN (36 dB) / 6000101 Poor (30 dB) / 6000201 Poor (36 dB, null successor), same documented paired fixture as 598. Log native A (first pass) per-symbol a priori equalizer output, actual DD gate, feedforward/feedback energy, phase/frequency and actual phase/frequency/tap changes. Log previous/following native probe error and pre/post recenter offset. At the existing stage-B audit, only attribute symbols when native pre-B frame samples exactly match the logged first-pass output and the frame did not slip. Check no updates when native DD says not reliable, except the always-native hard history shift; compare coded-bit signs to deterministic synthetic TX code only after RX. No synthetic truth or reference used in decisions. Prior known-probe threshold .25 and existing .35*dmin nearest-decision gate unchanged. Test whether the frozen flag (previous probe >.25 OR DD adaptation not taken), using prior probe only, catches ≥75% of wrong-hard symbols and flags ≤25% of hard-correct symbols on each fresh weak group. No fitting. First frame has no preceding measured probe; exclude from flag denominator. Attribution is wrong hard demapper bits (any of four per symbol), not proof that the actual DD constellation decision is wrong; actual gate and updates measured separately.

10 targeted waveform outputs reproduce 598 exactly outside CPU, six fresh trace-off/on outputs and all 16 rendered/reference fingerprints match. 252 actual known 6400S frame observations, all same-output and non-slipped; 63 identical initial/replay observations deduplicated by within-case block/frame, complete actual trace and LLR hash, leaving 189. Other modes or absent first-start B trace not scored as zero error. Native frame expected 256 symbols, no erasure within this matched subset. Parallel stage-592 reference audit independently checks 25 full exact B block disagreement totals against native, of 30 payload/coverage rows. No raw trace or data in Git.

## Native attribution (deduplicated)

| Synthetic group | Frames | Symbols with ≥1 wrong code bit | Wrong symbols still DD-adapted | Native flag among eligible wrong | Native flag among eligible exact |
|---|---:|---:|---:|---:|---:|
| Five enriched target seeds | 135 | 3953 | 223 | 3730/3953 (94.36%) | 2923/28047 (10.42%) |
| 6000001 AWGN | 27 | 0 | 0 | — | 0/6400 |
| 6000101 Poor | 9 | 606 | 85 | 521/606 (85.97%) | 690/1442 (47.85%) |
| 6000201 Poor | 18 | 1708 | 8 | 1700/1708 (99.53%) | 992/2644 (37.52%) |
| Three fresh seeds | 54 | 2314 | 93 | 2221/2314 (95.98%) | 1682/10486 (16.04%) |

Correlated symbols/frames, not independent delivery trials. The pooled fresh false-positive fraction masks failure on *both* independent weak groups; reject a confidence rule. Prior probe alone flags 2845/3953 target wrong and 2018/2314 fresh wrong, with 2275/28047 and 1566/10486 eligible exact flagged. Actual first-pass hard-code errors 6254 target, 3618 fresh; not decoded payload BER. 316 wrong-hard symbols across distinct observations while actual adaptation active; causal role of those updates not established. Native feedback history still shifts even if DD tap/phase updates are withheld.

Actual wrong onset:
- 5910301 replay A1 frame 2: 111 wrong coded signs, 23 wrong-hard symbols still adapt, prior native probe .037; subsequent frames 3–6 have prior >.25 and no adaptation on wrong symbols. B0 independent corruption mechanism unchanged.
- 5970101 A1 frame 6: 197 wrong code signs, 15 wrong-hard adapt; prior .012; frames 7–8 worse with prior .839/2.599. 5970201 A0 starts frame 6 with 71 wrong signs, 5 adapted wrong symbols, prior .004, then 434/360 errors after probe quality degrades. True-short twin shows related degradation.
- 5980101 A1 starts frame 0 with prior .034, 54 error signs and 9 adapted wrong symbols; frame 1 prior .080, 277 hard errors and 35 wrong-hard adapt. Later freeze cannot prevent errors caused earlier and/or fading. 5980201 A1 starts frame 0 with prior .014, 424 coded errors and 27 wrong-hard adapt; frame 3 prior .19, 234 errors and 42 wrong-hard adapt. Neither preceding probe-good nor actual DD update eligibility proves bit correctness.

## Fresh baseline and replay integrity

Both instrumentation arms: 2/6 exact first (both clean), 2/6 exact following (both clean), zero paired gains/losses/new candidate wrong, no extra clean or shifted exact following. New 6000201 long first wrong clean 1368/8176 with null successor; correct-prefix EOM at initial A/B 1368 (both first blocks bit exact). Same-start extended replay selected B0/B1 bit exact (B1 coded error count 2289→79→91→43), B1 soft .000435785 vs .00015; A1 has 611 payload errors, no full marker. This is previously observed physical-extent, soft and independent-agreement mechanism, not a new candidate regression. Now 15 research residuals, 14 wrong + one veto. Other three disjoint nonexact firsts remain **unclean** and must not count as successful delivery: 6000101 ordinary 6912/1128 and long 1128/8616 (following missing); long A0 has 2407 wrong payload bits, B0 exact, marker 1128. 6000201 ordinary 8064/1368 unclean, receiver selected 3200VS rather than 6400S, null successor. Track these under confidence/recovery and mode identity; no claim of a new clean wrong or proof of same trigger for unclean controls.

## Next test

Hypothesis: DD RLS weight and/or DD phase updates at early wrong-corrupted symbols worsen actual A entry state for later frames, despite a good previous known probe. Separate DD-only tap update from DD-only PLL update (and both) on same-waveform matched selected residuals 5910301 A1, 5980101 A1, 6000201 A1; preserve hard-decision feedback shift and all known-probe training; trace native actual LLRs before B, quality/extent and selected delivery, include new disjoint weak true-short/long and clean/null controls. Falsify if no paired A error reduction or if any exact hard/first/following/clean loss or new wrong/extra/shift. Any trace-only insight not a policy or receiver promotion. No guard/threshold/default changes; final 49 probe/25 direct/21 stock identity checks, whole original and research residuals, independent transmitter, architectures, interoperability/live and cost still required. W0 alternate after bounded C85; I11 remains separately conditional. 

## Reproduction

Linux x86_64 g++ 14.2 C++17 -O3, Python 3.12.16. Public source [598](feedback598-results.md) and [592](stage592-results.md), preceding checkpoint 86ff2315892892ac272c40b96df410888a7376e5. From root:
```sh
python tests/sindri/85/passA600.py --root . --out /tmp/passA600 --phase run
python tests/sindri/85/passA600.py --root . --out /tmp/passA600 --phase summarize
# optional --old /tmp/feedback598 for target output/fingerprint checking
python tests/sindri/85/stage592.py --root . --out /tmp/passA600 --phase summarize
```
Executed using copied verified 598 prepared source and freshly compiled trace. Deduplicate frame rows by file, case, block, frame, fingerprint. Source-only public reproduction, no fresh full-clone final acceptance. Trace and waveform data local only; no private evidence.

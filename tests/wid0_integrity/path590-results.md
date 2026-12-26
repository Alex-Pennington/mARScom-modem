# 590 — pre-bypass known-code delayed-path support and fade controls

**Decision:** keep I01/R04 open, reject earlier known delay support plus disappearing native finger activity as sufficient reason to enable an inactive finger. The retained first-damage case shows substantial earlier physical support at measured lag, but independently generated exact-delivery fading controls reproduce the same pattern. No target codeword scored, factor two unchanged, no receiver decision change. Advance C85 DFE-accounting diagnosis.

## Hypothesis and test

Follow [587–588](eligibility587-results.md), on all six native receiver header blobs verified against research HEAD 231b41e81acf0a6a2c0eb70d49b282d0928cb914. Native recovery_path_delay() is a const estimate from fixed known preamble sections, in samples, not from the disputed word. It selects a peak at least 2 chips away (0.45 times center peak as initial floor). At 4 samples/chip, nonintegral offsets bracket two native integer-chip fingers. Native membership uses previous decision-directed power above factor two times median noncenter power. The preamble estimate is not a measurement of instantaneous target-word gain.

Retain one earliest gate-bypass damage case; recheck audio receipt, endpoint, committed payload/marker and two prior complete known words. Use only actual prior transmitted bits (native tail-biting + interleave, rotation matching transmitter); instrumentation receives no target-word truth and logs only prior powers for that word. For each earlier symbol, correlate known code at center and exact measured preamble sample lag on same timing/PLL state. Compare summed squared known-dibit correlation to mean squared competing dibit correlation. Predeclare both complete earlier words require lag ratio >2 as necessary diagnostic support, not a significance test or acceptance gate. Check fixed lag against earlier and target estimates; compare bracketing integer fingers' power relative to actual native threshold. No trial-based lag search or candidate re-ranking.

Retained controls: exact waveforms not used by 587 or 588, at same block index with two prior whole exact words. Coverage target 1/1, exact controls 3/4 with measured lag (1 unavailable); all four instrumented recordings' received fields/bytes identical off/on and match archived receiver. Two other remaining exact recordings lack required block extent. No case ID, raw input or payload exported.

## Results

| Known earlier window | Center correct/other energy | Exact measured-lag correct/other energy | Delayed/center known energy | Native bracketing active (one or both) |
|---|---:|---:|---:|---:|
| target −2 | 3.272 | 8.125 | 2.227 | 40/40 |
| target −1 | 5.979 | 5.145 | .784 | 40/40 |
| damaged word | not scored | not scored | not scored | 8/40 |

Target preamble lag −10 samples on all three blocks. Brackets −3/−2 chips: power/threshold at first damaged word symbol 1.149/.602; at terminal .730/.802 (both inactive). Earlier support is known-code discrimination, not proof of instantaneous secondary-path amplitude or coherent phase at damaged boundary. Among three disjoint exact archive controls, two pass both earlier support tests; neither has both bracketing fingers inactive at terminal. Small selected retrospective subset, not independent statistical rate.

## Fresh paired physical controls

Two public deterministic 240-bit payload/noise seeds 5900101, 5900102; native-table synthetic transmitter; static real secondary at +10 samples; direct waveform and sample noise exactly shared across arms, 0 dB real AWGN relative to active direct RMS. Strong amplitude .65, weak .04, missing 0. All six acquired and delivered exactly; on/off all identical. Known lag ratio ranges across earlier windows: strong 11.43–15.32, weak 1.04–1.77, missing .96–1.53. Both strong pass support; all four weak/missing fail. Preamble lag +10 on both strong, zero on weak/missing; fixed true lag used in all these controls (including missing, not obtained by maximizing noise). Strong stays active all 40 target symbols. Weak/missing inactive all target symbols.

Follow-up falsifier after static controls: same two paired direct/payload/noise sequences and strong earlier secondary, ramp it to zero over first 128 samples at start of block 2. No new threshold or selection. **Both fade arms still deliver exactly** and satisfy earlier known support, but the bracketing set is active for only 12/40 and 7/40 target symbols, respectively; both inactive at terminal (power/threshold .349/.577 and .421/.456). Both preamble estimates remain +10. Thus the target pattern can arise under legitimate fading and does not discriminate wrong delivery from exact. The sign and static AM channel differ from retained moving negative-lag channel; this is a counterexample, not calibrated soft evidence for that recording.

No claim that target was caused by fade or that delayed path remains usable in disputed word. Do not activate fingers or use endpoint agreement as payload truth. Leave I01/R04 unresolved; require an independent target-time known anchor/held physical observation separate from disputed word/training, or pursue I02/I03 refinement-specific mechanism. Preserve all exact identities and null/paired protection. No need to retest static or fading panels.

## Reproduction

Linux x86-64 GCC 14.2.0 C++17 -O2 -ffp-contract=off, Python 3.12.16 NumPy 2.3.5. Script copies native sources; use an authorized local trace529-format archive for retained results (not provided publicly). Deterministic full waveform controls included; native synthetic TX uses receiver's public tables, not independent transmitter/interoperability evidence. Run fresh output directory:

    python3 -B tests/wid0_integrity/path590.py --root . --archive /path/to/authorized/archive --out /tmp/path590

Original static test preceded explicit fade arms; a second diagnostic replay of same four retained inputs added precise terminal-active aggregate, not new statistical samples. Eight unique fresh waveforms, four unique retained diagnostic recordings, 24 unique off/on native runs plus 8 read-only repeat invocations for aggregate verification. No full pool, receiver gain, changed acceptance or publication issue.

# 592 — Truth-side B-pass attribution (Appendix C / #85)

2026-12-26 · Diagnostic only · No candidate delivery, receiver defaults, or integrity criteria changed.

## Question and frozen bounded test

591 excluded missing DFE designs and borrowed CIR as the explanation of the soft-only rejection in the two exact B1 replays. A different hypothesis is that later stages add high-confidence errors despite improving predicted variance. Trace the actual first-pass input to B and each of its three successive equalization outputs. Use the new 5910301 truncation, the two existing soft-only exact replays 5840301 and 5860101, and two disjoint fresh seed groups 5920001/5920101 (each exact-prefix true-short/long twins, AWGN 36 dB and Poor 30 dB respectively). No sweep or admission change.

The diagnostic copies each stage's complex output and variance before/after equalization into the carried frame record and re-evaluates the native scrambler and symbol LLR function; the later block-decode hook knows the real B block/variant. Receiver never receives the synthetic truth. After decode, the test harness re-encodes the known synthetic payload with the same TX implementation's default FEC, interleaver, marker and fill. Score full padded codewords and payload separately. This is **not** an independent transmitter. Raw error and soft disagreement below are relative to known transmitted code bits, unlike native disagreement against the decoded word. A zero LLR is not counted. No gap/erase intervention. Limit comparison to the initial detected 6400S variant 0 start and its same-start replay, ignoring later 6400S successor acquisitions. Identical repeated block observations are deduplicated.

## Evidence

Six existing waveform rows agree with 591, excluding CPU; four fresh waveform rows match tracing on/off exactly excluding CPU. No new wrong clean first, second, or extra reports in the fresh sample. 5920001 returns both first and following exactly clean on both twins. Neither 5920101 twin is exact first or following; its ordinary twin has no matching B observation and the long twin gives an unclean 312-bit first. No coverage inferred for the missing observation.

17 distinct initial/replay block observations plus one explicit missing case marker; 15 exact full-word B observations reproduce all native final nonzero/incorrect counts, worst soft numerical difference 1.01e-13. For the three targeted long twins the important replay blocks are:

| Seed/block | Full padded word errors A/B | Payload errors A/B | Before B → B stage 1 → 2 → 3 hard code errors | Truth-side soft fractions before → 1 → 2 → 3 |
|---|---|---|---|---|
| 5910301 B0 | 0 / 397 | 0 / 397 | 0 → 351 → 515 → 646 | 0 → .027324 → .003770 → .008407 |
| 5910301 B1 | 193 / 0 | 18 / 0 | 468 → 147 → 29 → 15 | .002546 → .000555 → .000072 → .000047 |
| 5840301 B1 | 0 / 0 | 0 / 0 | 610 → 253 → 76 → 43 | .001574 → .000708 → .000259 → .000175 |
| 5860101 B1 | 20 / 0 | 0 / 0 | 437 → 218 → 134 → 73 | .001045 → .000828 → .000652 → .000402 |

**Localized new diagnosis:** 5910301's 8,504-bit payload has embedded marker at 400. Normal A selected wrong-length clean prefix. At the same-start continuation replay, A0 is entirely correct but B0 introduces 397 payload errors. B1 is entirely correct but A1 carries 18 wrong payload bits plus 175 other errors in padded word. Both passes see the correct final marker in replay; neither full pass has the entire exact message. The receiver's existing independent-agreement check correctly vetoes this disagreement. Do not treat splicing A0 and B1 using truth as a viable receiver policy.

B0 errors start in frame 3 (185) and frame 4 (166) at **first** B iteration from zero pre-B errors, spread to frame 5 (104 errors at last iteration), 646 total. Stage 1 wrong LLR magnitude sum 10,438.477, stage 2 1,234.934, stage 3 2,552.626. The corresponding block-average predicted variance is .0061 → .0087 → .0428 → .0324; not monotonically decreasing, nor was wrong mass monotonic. In contrast B1 improves at all three stages for all three targeted seeds; 5840301 and 5860101 exact B1 still exceed the frozen native .00015 soft guard (respectively .000175312 and .000401858). 5860101 stage 1 wrong mass temporarily rises 240.682→287.844 while hard count falls; stage 3 has 157.104 mass. 5840301 normal long B0 also adds 11→13→24 hard code errors from zero while both full words remain exact; replay does not reproduce those errors. Thus a blanket belief that B-stage changes imply wrong delivery is false.

Reject the simple explanation that **later** B iterations universally produce increasing wrong mass despite decreasing variance on soft-only B1 rejects. They generally repair the actual target B1 errors, but not to the native guard threshold. Distinct localized first B-stage corruption of 5910301 B0 is actionable. A separate question is how much of first-stage corruption is due to CIR interpolation/neighbor decision contamination versus DFE feedback; test same known synthetic A/B targets with B-stage CIR and independent probe residual provenance and native linear-vs-cubic shadow ablation, with disjoint controls. No payload truth available to a receiver, no mixed-pass acceptance or reduced guard. Keep W0 I03 refinement mechanism next in ranked alternation to prevent starvation.

## Reproduction

Source and prerequisites: [591](dfe591-results.md), [589](spatial589-results.md), [85 kit](../README.md). This run used the verified 591 staged build source and Python 3/g++ C++17 -O3 on Linux x86_64. From repository root, with the same public source pins and Python/g++ prerequisites:

```sh
python tests/sindri/85/stage592.py --root . --out /tmp/stage592 --phase run
python tests/sindri/85/stage592.py --root . --out /tmp/stage592 --phase summarize
```

The observed execution used `--prepared` with the already built 591 source, then a newly compiled 592 binary; summarization also used `--baseline` pointing at prior 591 traces for exact non-CPU equality on target rows. The default full preparation route has not been independently rerun from a fresh clone. No raw bits, LLRs, waveforms or build products committed. Four disjoint waveform rows are a trace-noninterference check, not statistical or interoperability acceptance. The complete 49 probe-assisted /25 direct /21 stock identities and full regression panel remain unchanged in scope and were **not rerun**; no candidate or breakthrough claimed.

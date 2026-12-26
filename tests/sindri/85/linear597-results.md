# 597 — Held-out first-stage linear transfer and two fresh baseline wrong accepts

2026-12-26 · Preliminary integrity diagnosis; no receiver regression or production change.

## Frozen test

594's first-B-stage linear-only interpolation arm repaired one targeted wrong first and withheld another, without a fresh gain. Test transfer on six new fixed seed groups (12 actual waveforms, ordinary true-short and longer-with-embedded-marker twin per group). Keep every native quality/replay rule and later-stage cubic interpolation. Compare the default cubic arm and linear arm on identical synthetic payload/audio. No target included or repeated. Seeds/settings frozen before execution: 5970001 AWGN 36 dB 3200 boundary; 5970101 Poor 30 dB 3200 quiet64; 5970201 Poor 36 dB 6400 quietblock; 5970301 Poor 36 dB decoy quietblock with null successor; 5970401 Poor 27 dB 6400 boundary; 5970501 AWGN 30 dB decoy quiet64 with null successor. Falsifiable advance: added clean-exact delivery on held-out inputs, zero newly wrong or exact/raw/clean/following losses, false completions or shifts. No full frozen acceptance until independent validation. All 12/12 paired rendered FP32 audio, expected first/second payload and join fingerprints and lengths match (FNV-style 64-bit fingerprint, not cryptographic source provenance). Same native transmitter/generator. No raw inputs, payload bytes or traces committed.

## Paired results

| Outcome | Cubic | Linear | Paired gains / losses |
|---|---:|---:|---:|
| Exact first (regardless of clean) | 7/12 | 7/12 | 0 / 0 |
| Exact clean first | 5/12 | 5/12 | 0 / 0 |
| Exact following (regardless of clean) | 6/12 | 6/12 | 0 / 0 |
| Exact clean following | 5/12 | 5/12 | 0 / 0 |
| Wrong clean first | 2/12 | 2/12 | 0 newly wrong / 0 removed |
| Wrong clean following | 0/12 | 0/12 | 0 / 0 |
| Extra clean reports | 0 | 0 | 0 / 0 |

All 5 shared exact-clean following starts identical, zero shifts. Four null-successor waveforms produce no clean following or extra report. No new *candidate-induced* wrong or loss. Both newly observed wrong baselines are reproduced in the linear arm. Previous 594 six fresh rows also had zero paired gains/losses; these 12 are separate. No inference from paired aggregate rates alone: the individual pairs agree.

## Two new unresolved research baselines

- **5970101**, 30 dB Poor 6400S→3200S: true long first is 7,136 bits; both policies report 1,680-bit **clean exact prefix** ending at embedded marker (zero wrong compared prefix bits). Following 512-bit burst exact clean. True short twin exact clean first and following. Same-start bounded replay gets exact 7,136 bits in both; selected B1 fails native soft guard .000933045 vs .00015 in cubic, raw .005859375 and SNR 18.3956 pass. A1 fails raw/SNR/soft (mask 11) and A has no final marker. Replay fails native clean and independent agreement (mask 130), rather than lack of continuation evidence. No promotion.
- **5970201**, 36 dB Poor 6400S→6400S: true long first is 8,784 bits; both policies report 1,464-bit **clean exact prefix** at embedded marker. Actual A reports 8,784 and B reports 1,464 initially; selected B one block while processed two and next detected, exposes existing bounded selected-extent diagnostic. The following 512 bits are exact but native unclean, not a clean success. True short twin exact but unclean first, following exact clean. Same-start extended replay exact clean 8,784 in both; both A/B markers at 8,784 but independent agreement fails (only mask 128) and A native raw/SNR/soft fails, exactly the existing agreement problem, not marker proof. Existing diagnostic-only extra replay reports no eligible agreement/no veto; no guard relaxation.

Both wrong firsts are new independent synthetic seeds, not a regression introduced by the first-stage linear ablation. Add two cases to existing C85 mechanisms (native soft+agreement and selected/processed extent with matching EOM but payload disagreement), bringing the tracked research residuals from 10 (9 wrong +1 veto) to 12 (11 wrong +1 veto). Original frozen seven unchanged. No reason to restart old panels.

## Decision

Reject first-stage linear as a transferable correction: 0/12 held-out added exact-clean firsts, no correction of two baseline wrongs. Keep 594's one targeted repair and one veto only as preliminary mechanism evidence. Do not publish a breakthrough issue, change production, or relax raw/soft/independent agreement. Next C85: diagnose later-stage DFE feedback reintroduction on 5910301 with separately frozen per-stage input decisions (no truth, no mixed-pass selection), and include 5970101/5970201 actual A/B error provenance in the bounded audit; next disjoint controls, no repeated 594/597 panel. Require preserved all 49 probe-assisted primary exact following identities, stock/direct 21/25, all original and new residuals plus full independent regression/interoperability/live/cost gates. W0 ranked timing observation continues separately. No operator action required.

## Reproduction

Linux x86_64, g++ 14.2 C++17 -O3, Python 3.12.16. Source pin a2e4d10f9b80bc9198022d80e61872d3d9456541, [594](cir594-results.md), [592](stage592-results.md). From repo root:

```sh
python tests/sindri/85/linear597.py --root . --out /tmp/linear597 --phase run
python tests/sindri/85/linear597.py --root . --out /tmp/linear597 --phase summarize
```

Executed via freshly built 594 copied source from previously verified 592 prepared tree, added trace-only waveform/reference hashes to harness and freshly compiled the 597 executable. Full preparation on independent fresh clone not yet executed; no private evidence needed for this synthetic fixture. No full 49 trial, native ARM64, independent transmitter, interoperability/live/cost acceptance or breakthrough claimed.

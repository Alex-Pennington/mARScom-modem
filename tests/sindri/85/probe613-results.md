# 613 — Held independent mini-probe prediction versus native frame confidence

**Decision (December 26, 2026): weak-channel risk signal, not an integrity or delivery gate.** The disjoint native study confirms intermediate overconfidence and sometimes persistent error; short-fit and preceding-probe held residual have overlapping distributions, including rescued exact firsts. Two new wrong-clean embedded-marker firsts have *zero* matched hard symbol errors and low held residual. Do not let a channel-quality score authorize a first-burst end or reject good following recovery.

Four new independent seed/channel groups 6130101–04 (AWGN 27, Moderate 30, Poor 27/23 configured dB), each matching the 610 fixture families true-short, true-long, earlier-marker-long and filtered null. No 610 seeds or earlier panels. Exact stock native RxConfig, unchanged A/B passes, same payload/reference and presentation hashes across trace-off/on arms. 16/16 output identity. Physical short/long renders are not identical waveforms. Truth only used in scorer. At matching true first grid (native m=6400S, no mode override/slip), dump actual received T/2 samples and native first 31-symbol mini-probe. Model 13 complex taps (±3 symbols), 49 interior observations. Use first 28 rows to fit ridge, six-row guard, final 15 held rows; compare both local training coefficients and preceding adjacent probe coefficients (same base/grid, no gain refit). Held samples excluded from shadow estimation; native receiver itself uses probe observations, so this is a held shadow diagnostic, not an independent receiver acceptance panel. No candidate selection, normalization change, flag or threshold. Residual is raw normalized observed waveform prediction error, not equalizer noise variance in the same units.

| Family | Exact first | Exact clean first | Wrong clean first | Exact clean following |
|---|---:|---:|---:|---:|
| True short | 2/4 | 2/4 | 0 | 2/4 |
| True long | 4/4 | 2/4 | 0 | 2/4 |
| Embedded long | 0/4 | 0/4 | 2 | 4/4 |
| Noise only | — | — | 0 | — |

Four nulls have zero bursts; no wrong-clean following or extra clean. Wrong clean firsts: 6130101 length 304 bits, 6130102 1768 (full true-long messages 8472 and 8408 bits, respectively); the matching true-short controls exact clean at those lengths. All nine available physical first frames per wrong-clean first have zero hard symbol errors at B1 and B3; shadow local held maxima .009247/.014578, neighboring .012231/.038206. Their physical exact clean true-short twins have local maxima .009513/.015017, neighboring .013192/.070948. This is evidence of **content/endpoint ambiguity even with good physical reception**, not a candidate-induced regression, and not an OTA prevalence estimate. Add these two new IDs to the existing C85 mechanism rather than creating a duplicated mechanism.

180 nominal signal frames across 12 inputs; 18 absent from two lack-of-matched-first short acquisitions, 27 absent from ≥1 stage, 135 common native frame matches. All 135 have local-held mini-probe score; 94 have adjacent same-base score (41 lack eligible preceding matched same-grid probe). 34,560 symbols and 138,240 native hard-bit decisions per matched stage.

| Native stage | Lost /135 | Wrong hard symbols | Wrong hard bits | >=64 wrong symbols and not-lost* | Actual residual >=4× predicted |
|---|---:|---:|---:|---:|---:|
| A | 22 | 3,910 | 6,215 | — | 0 |
| B1 | 0 | 1,322 | 1,780 | 9 | 2 |
| B2 | 0 | 1,109 | 1,509 | 8 | 4 |
| B3 | 0 | 1,098 | 1,503 | 8 | 3 |

* A has 24 distressed frames including lost; all B none lost. B1 max actual/predicted 14.027. B3 three frames worse than A, unlike 610; 3/9 B1 distressed improve to <64 wrong symbols at B3, but some previously less distressed become distressed. Examples: 6130104 embedded frame10/11: 3→135→128→144 and 0→123→133→163 wrong symbols. Both B1 underestimates (11.90×/14.03×) are one seed and same waveform, not two independent positives. 6130104 exact unclean long frame10: 76→83→8→3, prior held .372; frame11: 154→93→51→66, prior .331. The shadow residual cannot on its own decide retention.

| Shadow metric | B1 >=64 positives / negatives | Positive min / median / max | Negative min / median / max | Descriptive pairwise AUC |
|---|---:|---|---|---:|
| Local held | 9 /126 | .020876 / .355281 / .880362 | .003539 / .013135 / .695406 | .8386 |
| Adjacent held | 7 /87 | .331403 / .830458 /1.548003 | .004324 / .030860 /1.320860 | .9113 |
| Local, B1 actual/pred >=4× | 2 /133 | .603056 / .741709 / .880362 | .003539 / .015017 / .695406 | .9850 |
| Adjacent, B1 actual/pred >=4× | 2 /92 | .830458 / .872711 / .914964 | .004324 / .037476 /1.548003 | .9348 |

These are descriptive matched frame comparisons, not independent case-level ROC or thresholds. Observed positive ranges overlap negatives; a hypothetical cutoff at minimum distressed local score flags 53/126 non-distressed frames including 33 within three exact firsts (5 clean); adjacent flags 20/87 including 11 within two exact firsts. Never tune such a cutoff. Three B1 distressed but later B3 <64 have local .0223/.3169/.5354, adjacent .3720/.7594/1.2385. Thus both low and high scores can occur on repairable frames. The 2 overconfidence positives depend on one seed, no useful independent bound. Reject use as admission/blanket veto; I08 remains open. The correct-end ambiguity of C85 is distinct from poor channel quality. Next after bounded W0: seek independent protocol-valid evidence of actual continued data after otherwise clean early-marker acceptance, with legitimate short and real successor decoys and exact/unclean cases; don't repeat 609 chain or native 610/613 confidence. No guard relaxation. Preserve all original seven, now 20 tracked research residuals (19 wrong/one veto), 49/25/21 identities and all regression/interoperability/live safeguards.

## Reproduce

Linux x86_64 GCC 14.2.0 C++17 -O3, Python 3.12.16, NumPy 2.3.5. Fresh output path outside Git. No private fixtures.

```sh
python -B tests/sindri/85/probe613.py --root . --out /tmp/probe613 --phase run
python -B tests/sindri/85/probe613.py --root . --out /tmp/probe613 --phase summarize
```

No qualifying candidate, full independent acceptance, Pi validation, public breakthrough issue or production change.

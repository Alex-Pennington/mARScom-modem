# 624 — misleading 75L codeword support originates before soft quantization; selected receiver is coherent single-tap

**Decision:** reject a multi-tap weighting or quantizer-only explanation for these two selected wrong-good messages. No receiver candidate. [Frozen plan and implementation](rake624-plan.md), public freeze `1493b1e855ef4cc4ea6dedb7c10ba4e84404eb09`; actual public source c742cd545d02e58e4d5e42a8aeceaa887a60440d. Native file decoder, same-input on/off, no changes to receiver decisions, no raw artifacts in Git.

Eight unique waveforms, 16 native scored arms, 16/16 trace-on/off complete report and code/audio digest identity (32 calls). 4/4 old excised reports match original exact fields; 2/2 published old wrong-case no-excise summaries match. 8/8 same-audio pairs, both fresh clean/speech groups same underlying wanted/noise. Exact reconstructed pre-update weight on 10,642,624 tap-set entries, weighted energies within 2e−13 relative tolerance, 64,520 actual selected sets and 122,968/122,968 code-order soft bits exact; p and worst-block p exactly reconstructed within 1e−14. Two clean pairs align complete geometry/extent and are identical native code and output (zero exciser-hit frames); all six speech pairs fail alignment because unexcised misses lack EOM (every 7908 vs 7552 scored bits, also carrier and selected profile differ). Do not compare per-set excised/unexcised metrics as if aligned.

| Group, exciser on/off | Exact on | Wrong accepted on | Miss on | Exact off | Wrong off | Miss off |
|---|---:|---:|---:|---:|---:|---:|
| Four deliberately selected old speech rows | 2/4 | 2/4 | 0 | 0/4 | 0 | 4/4 |
| Two disjoint fresh speech rows | 2/2 | 0 | 0 | 0/2 | 0 | 2/2 |
| Two matched fresh clean rows | 2/2 | 0 | 0 | 2/2 | 0 | 0 |

All **six excised speech winners use the fixed single-tap coherent retry**, 3960 coherent sets (11 long blocks); clean winners use the 233-tap primary. Off speech winners use 233/309 tap noncoherent RAKE, no true EOM, 1743–1841 reported payload errors; not a repair. Hence weights across taps cannot account for the actual wrong chosen words. The coherent estimator uses one pilot-sum FFT-derived linear phase per block; codeword support can predate rounding without every channel bit preferring the wrong path.

| Old wrong case | Accepted wrong payload bits | Wrong chosen coded bits | Continuous signed support positive / opposed | Sum at wrong-code positions | Saturated wrong |
|---|---:|---:|---:|---:|---:|
| 11499 | 12 | 18 | 9 / 9 | +76.0065 | 0 |
| 11524 | 2 | 10 | 6 / 4 | +38.9322 | 1 |

All 28 differing coded bits have nonzero continuous support; 15 support the wrong codeword, 13 oppose it. Continuous net positive on both before int8 quantization. Unweighted raw square-root energy / strongest-weight tap (identical for one tap) supports the wrong coded bits 8/18 and 7/10, respectively. These observations are not alternative decoded delivery outcomes. Combined with [623](trellis623-results.md), the wrong information path is not a finite-traceback artifact and no global cap or multi-tap threshold is warranted.

Spectral association: full in-band FFT energy retained on the two wrongs 0.2394% and 0.1995% (mixture, not desired power). At nearest frame centers of the 18/10 erroneous physical sets, median retained mixture energy was 0.01593%/0.02389%, versus 0.5364%/0.4208% over all selected full-block physical sets. All affected sets distinct within each case; this is selected association, not evidence that excision removed wanted energy or a sufficient gate. Whole-frame retained shares overlap exact controls (0.2069%, 0.2003%, 0.1992%, 0.0330%). Both fresh speech cases exact with excision. No new independent wrong-good positive, no validated gain. No gate change or ARM/issue.

**Next I13 625:** isolate coherent retry block-constant linear phase. Use selected native complex Walsh pilot-sum residual, leave target set and ±8 neighbors out, separate two fixed disjoint windows on each side; require agreement before local residual phase rotation in shadow only. Keep full native scored identical to actual native selected decode, use same native gate in shadow and exact marker/payload. Old wrong/exact controls and disjoint fresh groups; no truth in correction, no retuning or candidate absent independent gain and controls. Distinguish shadow from receiver selection. If no independent positive, move after one bounded test to another ranked integrity mechanism (C85 or I12).

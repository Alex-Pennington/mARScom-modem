# 671 · Does uncoded C12800US retain local evidence of wrong decisions?

December 28 · P0 I23 · Sindri · [Baseline evidence](dip665-results.md)

On stock 8441166 with the pinned #90 channel and paired file and stream
paths, use seeds 6710101 clean and 6710102 noise. Compare intact 240 bytes,
genuine short 120 bytes, full input at one quarter level (scale the whole
received waveform) and the 2400-sample first-data dip at 18316 with floor
0.95, 0.85, 0.65, 0.30 and 0.00. Scale the deviation from unity of the
original absolute cosine. Hold probes and all samples outside the dip
fixed relative to the full input. Require exact clean, short and uniform
level controls. Verify instrumented outputs against unmodified decisions.

Measure native absolute soft bits in the selected 12800 variant. For the
first 256-symbol block count errors despite saturation at 50 and compare
the minimum absolute soft bit and maximum count below one in any 16-symbol
window against all valid controls. As an alternative, measure the minimum
16-symbol mean equalized energy relative to the block mean. Do not select
windows from truth or change delivery. Reject a single monotone risk score
if a clean wrong scores no worse than a clean exact. Analyze damaged or
missing endpoints separately from clean wrongs. These are two dependent
arm sets, without a rate claim or independent implementation. No wrong
passes, extensions, valid losses or changes to the 49 protected recoveries
allowed before considering any candidate.

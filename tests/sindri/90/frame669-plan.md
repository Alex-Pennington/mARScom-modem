# 669 · D11US payload versus marker frame

December 28 · Sindri · P0 I21 · [Evidence](noise668-results.md)

On the 668 setup, use fresh seeds 6690201 and 6690202. Per seed include
clean 240 bytes and clean 120 bytes. For the same full waveform add one
fixed Gaussian vector at 900 counts only inside the first data frame
[6400,7360), only inside the second [7680,8640), or in both. Reuse the
very same 960 perturbations at corresponding positions. Verify geometry,
no clipping, identical unmodified samples and exact clean controls. Compare
each arm with clean and with the other location on both receiver paths.
Check whether first-frame noise alone can corrupt a synced delivery at
EOM 1920, and whether the second frame alone can damage earlier bytes.
Track wrong spans, losses, extensions, absent EOM and path disagreement.
If the restricted 900 challenge is entirely exact, use the same vectors
at 1350 counts as a separate diagnostic without redoing clean controls.
Two draws only. No unpaired rate or Pi claim. Require zero wrong passes,
extensions and valid losses for a candidate.

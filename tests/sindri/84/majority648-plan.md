# I15 · 648 · When one sign cannot describe a 150L block

December 28, 2026 · Sindri · P0 · offline codec diagnostic following [647](persist647-results.md). No receiver or gate changes.

Use the public 150L encoder on 200 bytes from the low byte of each successive C++ mt19937 draw, seeds 6480101 and 6480102. Use only the first 288 frames. For each seed start with clean and whole-block negative controls. Invert complete frames starting at 8 and 116 for lengths 24, 136, 140, 141, 144, 148 and 160. Include split controls at start 8 length 160 reversing probes alone and data alone. Keep seed 2 separate as confirmation. No seed selection.

Test the 647 hypothesis that more than 140 opposing frames among 5–285 indicates a required global sign change. Use signed probe projection against the native first-five decision. At fixed +2 dB compare offsets 0 and 4 before flush on the first 686 decided bits. Record zero-weight coded positions and the nonzero hard FEC disagreements on re-encoding each decoded prefix. Test whether fewer disagreements identify the exact offset when only one is exact. Report ties, neither-exact and lost exacts. A lower error count alone is insufficient.

As a separate diagnostic, reorient entire frames according to each local probe sign, copying the last usable sign for the two boundary frames. Check split controls for damage. Cross-check on available 647 first-block captures separately. Require no corrupted or lost exact prefix for further consideration. No inference about delivery, completion or channel prevalence. Any future receiver change must also retain all gates, marker-free support and 49 Appendix C recoveries, with no accepted corruption, early wrong passing blocks, extensions or exact losses.

# I15 · 646 · Can window disagreement protect the first block?

December 27, 2026 · Sindri · P0 diagnostic following [645](step645-results.md). Freeze before inspecting new captures. No changes to delivery. Use the native #84 source b27729a2a157c06c3eaf627c3638b86887f6d7db and 480-sample API chunks. At fixed acquisition compare the first five-frame sign to three independent reads of disjoint frames 8–12, 16–20 and 24–28. Each window starts on the same scrambler phase. Flag any disagreement, and separately count unanimous opposition of the three later windows. Repeat each read on its exact complex negative to check true sustained signs. Record vote availability relative to first returned block. Never use payload truth to vote.

Two new Python Random seeds 6460101 and 6460102 each supply 200 bytes with no earlier exact end marker. Use the 645 waveform generator and compare the following cases per seed.

- Clean, whole PCM sign reversal, and 642 Gaussian noise at −1.75 dB with payload seed plus 1000. Score actual marginal outcomes and retain the earlier exact 644 H1 −2 and original −1.75 as separate saved controls.
- Reverse PCM from sample 254520 plus 800 times frame 0.5, 2, 10, 26, 36 or 300 through EOF. This tests early, interior and late disruptions.
- Clip the marked signal at frame 576 without extra silence. Separately encode its first 179 bytes without EOM via native TX. Account for the six flush bits and block padding as one extra byte, never assume 180 user bytes. Compare correct legacy prefix and extent separately.

Require file/stream bytes, verdicts and block summaries unchanged by measurement. Score accepted payload errors, length, exact marker, earlier wrong passing records, missing records and fallback separately. A standalone warning rule fails if it misses a wrong accept or would suppress any exact control or intact legacy prefix. Distinguish correct but incomplete prefixes from corrupt data. If votes fail, inspect the local probe evidence surrounding the transition on these captures. Preserve all 49 Appendix C gains and existing gates. No population, production or live timing claim.

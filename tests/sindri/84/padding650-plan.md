# I15 · 650 · Does coded padding disqualify false alternate markers?

December 28, 2026 · Sindri · P0 · Diagnostic only, no changes to delivery or transmitter behavior. Follow [649](endpoint649-results.md).

Use 150L equalized symbols. Decode both signs with one native probe SNR. Locate the first marker on each sign. For a marker at bit p with 144 following decoded zeros, inspect the corresponding combined coded positions from 2(p+176) to the end of that 720-bit information block, before Viterbi decoding. Also count individual deinterleaved repetitions. Require a complete observed block and positive evidence at every expected combined position. Negative values contradict zero. Count erasures separately. Missing, incomplete and zero-length padding is indeterminate. Keep earlier quality failures and streaming releases separate.

Revisit 6490201/2 unmarked late decoys and the stored 647 file captures. New C++ mt19937 seeds 6500101/2, low byte per draw, 300 bytes each. For each seed:

- Encode marked payloads of 200, 247, 248 and 249 bytes to cross the exact 270-byte boundary including marker and flush. Also reverse all symbols of the 200-byte case, invert its first five probes (five complete probe segments), and cut its last frame. Include the first three whole blocks of the 249-byte case.
- Send 200 ordinary unmarked bytes. Starting at byte 178 replace four bytes by the inverted marker, then fill with ones. Compare complete 200 and 269-byte unmarked inputs with a 300-byte unmarked transmission cut to its first three blocks. Also cut the ordinary 300-byte control there. Pair the cut decoy with a genuine marked 178-byte message.
- First seed diagnoses, second independently checks the same inputs by design. Reject sufficiency on any corrupt marker that passes. Record missing or invalid cases. Require no extension, wrong release, accepted corruption or lost exact in any future change. Preserve existing gates, marker-free interoperability and 49 Appendix C recoveries.

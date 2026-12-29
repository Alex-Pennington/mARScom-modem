# 1027 · Playback preserves the 968 timing control and repairs its noisy rival

December 29 · Sindri · P0 I22-P · preliminary. The unchanged half
feedback trial has zero payload errors across six [968](held968-results.md)
conditions. On 9680102 stock and trial were both exact at 0, +0.25 and
−0.25 input sample. On 9680101 the trial repaired 29, 30 and 8 bit
errors respectively. These are three correlated variants of a single
previously studied failure. No independent gain or population estimate.

All trial results were 150S, success, EOM, 240 bytes, 0.505–16.505 s.
Stock bytes came from native soft evidence checked against the receiver
at capture. The 968 log retained success and EOM but no timestamp fields.
The trial window matched the expected unpadded window. Direct stock
timestamp parity on these six is unverified. No repeat of stock.

After [968](held968-results.md#reproduction) with the saved cache use
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/timing1027.py "$D" "$HELD"`.
Require all six rows with the counts above. [Driver](timing1027.py)
checks PCM digests and stock reconstruction before each trial. The
measured run used the same binary as [1025](half1025-results.md).

## Frozen timing and tail crossover 1028

Test whether the 1026 and 1027 findings generalize jointly. Freeze
the unchanged 1025 build. Use two fresh seeds 10280101 and 10280102
at sigma 30000. Cross noisy +0.25 and −0.25 input sample with 0
and 3 s trailing I/Q zeros. For each seed include unshifted intact,
power-matched pure dip and Gaussian null from 1025, all padded 3 s.
Check stock and trial on identical I/Q and compare metadata directly.
Require every signal accepted 150S with EOM, 240 bytes, identical
window within pair, all intact and pure exact, no null detections,
no lost exact, no new or changed wrong, at least one noisy repair
and no loss of that repair anywhere else within the seed (all four
trial payloads exact for any repaired seed). Stop on harm. No tuning
or further seed extension for an inconclusive result. Only a pass
advances to ARM64. Treat seed as unit and keep 1025 separate.

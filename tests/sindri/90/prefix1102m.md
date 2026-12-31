# 1102m · Can a verified prefix include wrong bytes before a clipped block?

**December 31 · Sindri · P0 I07 · first check of [#100](https://github.com/Alex-Pennington/mARScom-modem/issues/100) after [#103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480).**
The parser withholds the last six bits of the preceding block, rounded
to bytes. The [1102l clips](check1102l-results.md) altered only the
first byte of the incomplete block. Here a supplied claim first differs
*before* it. No production changes, live traffic or receiver inference.

## Frozen design

Use two 360-byte 600L blocks, no EOM. At each distance 6 through
25 bits inclusive from the boundary (1 is the last bit), select one
nonmerging difference with the least coded weight in block one.
Break ties by fewest input changes then earliest bit positions.
Cross-check with the C++ transmitter. Separate changes hidden by
the last two frames from changes carried into the next block.
Test the exact claim on each input. Same wave for all claims,
full and clipped after the first block plus one frame of margin.

Use fixed timing and a matched root-raised-cosine filter. Add complex
white noise before the receive filter, referenced to a unit symbol
at 2,400 symbols/s and nominal 3 kHz bandwidth. Run 11023000 at
5 dB and 11023001 at 7 dB on all distances. Freeze the held-out
11023002 and 11023003 at the same respective levels on distances
6, 9, 12, 16, 20, 25. No tuning. Include a clean full and clipped
control at 11023004 with the same six distances. Claims on one
signal are dependent. These new fixtures cannot reconstruct an
unpublished waveform from the issue.

## Decision

Require identical strict and ordinary parser decisions, no promotion
on receiver failure, no altered byte within the reported verified
prefix, no wrong whole claim called real and no lost supported exact
claim. Report abstention, false full credit and wrong prefix credit
separately. Compare the existing 48-bit diagnostic on the preceding
block using only available observations. Count whether it distinguishes
bad credit from genuine exact prefixes. This is a readout only.
Do not change credit or count an abstention as a recovery.

# 1102r · Can a competing QPSK point expose a false 1200S approval?

**December 31 · Sindri · I28 cycle 1** for the distinct 1200S cases in
[#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99).
Keep [600S](local1102p.md) separate. Use [#103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480)
and the fixed-timing, unmarked playback procedure of 1102p. Four blocks
of 90 bytes. No live path, decoding, repair, power change or promotion.

## Frozen comparison

Use two NumPy SeedSequence children per seed for payload and filtered
complex white noise, respectively. Use the 1102p noise scaling. Initial
11030000–03 at 8 dB, 04–05 at 9 dB, 06 clean. Held out 11030010–13
at 8 dB, 14–15 at 9 dB, 16 clean. Alternate stock and trial order by
claim index plus seed offset. Hold the waveform, claim and timing fixed
within pairs. Require matching stock decisions, both parser settings,
and no promotion of a failed receiver. Count independence by signal.

For every single flip that remerges in the same block, invert the
interleaver and combine the changes to each dibit by XOR. Score symbols
only in the first 34 frames. Use the claimed Gray point and the actual
alternative after scrambling. Their squared separation is 2 for a
quarter turn and 4 for a half turn. Verify injected positions and
rotations with the C++ transmitter. Within each of the four blocks
use the first and last minimum-distance bits, the first intermediate
distance bit and the first fully visible bit, in ascending bit order
within ties. Add the true claim once on the same waveform.

On a stock whole approval only, search all remerged one-bit alternatives
with visible squared separation below 20 in all four blocks. Use 1102p
probe gain and noise estimates, resetting at every block. Sum the
reduction in squared residual divided by noise, clipped to ±10 per
changed point. Withhold all credit when the best score reaches
ln(number of searched alternatives / 10⁻⁶). The cutoff is a fixed
rule, not a probability estimate. Retain every other stock verdict.

Require at least one prevention on held-out signals, zero remaining
false approvals, no wrong partial credit, no new wrong, no exact loss
and complete clean controls. Stop before held-out if initial safety
fails. Report CPU and memory separately. Never tune to these seeds.

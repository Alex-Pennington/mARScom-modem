# Turbo equalisation in appc_rx

Cause (conformance/findings/appc_rx-two-path-fading.md): on two paths of similar strength 4.8
symbols apart the DFE feedback taps are 0.5 to 1, and one wrong hard decision spreads over the frame.

## Design (src/turbo.*, src/fec.*, `SecondPass::turbo_block` in src/appc_rx.cpp)

Waveform facts come from MIL-STD-188-110B Appendix C as recorded in docs/SPEC-NOTES.md: 256-symbol
data frames with a 31-symbol mini-probe (known symbols, treated as exactly known), the tail-biting
K=7 rate 1/2 code punctured to 3/4 (mask 1 1 1 0 0 1), the block interleaver of Tables 15 and 16,
the bit groups of Tables 5 to 9 (first bit MSB) and the per-frame scrambler.

1. Round 0, no priors: a sequential MMSE equaliser with soft feedback (`siso_dfe_soft`). Per
   32-symbol segment one filter is designed with the passed symbols at the variance left by their
   posterior (fixed point with the posterior-variance table), the symbols ahead at the prior; the
   passed symbols are fed back as posterior means, not hard decisions. Output: extrinsic max-log bit
   LLRs from the Gaussian output (mu, sigma^2 = mu - Es mu^2; the 16/32/64-QAM tables are not unit power).
2. Deinterleave, decode with a max-log BCJR over the circular trellis (`conv_bcjr_tb_r34`), extrinsic
   coded-bit LLRs scaled by 0.5, re-interleave.
3. The extrinsic LLRs become symbol priors (mean, variance) for the same equaliser (priors cancel the
   symbols ahead, posterior means the ones passed), which gives the next round.
4. Channel re-estimation: from rounds 0, 1 and 3 the decisions (equaliser plus prior LLRs) replace the
   hard path's in the probe-anchored least-squares estimates, then the segment channels are rebuilt.
5. Up to 16 rounds, stop when the decoded block is unchanged. The block is used when it re-encodes
   with less disagreement than the hard path; only blocks the hard path decodes at raw BER >= 0.006 go
   through the loop (`RxConfig::turbo_*`, `appc_rx --turbo N`, 0 = hard path only).

## What did not work (appc_sim, 9600VL, poor, 33 dB)

- Parallel soft cancellation (Tuchler) from a linear first round: linear MMSE leaves 15 percent coded-bit
  errors; the decoder returns nothing and the loop diverges.
- Cancelling only the passed symbols while the filter assumed the ones ahead known: worse with good priors.
- Bidirectional first round (forward plus backward, summed LLRs), and damping of the priors: no gain.
- Max-log scale 0.75 or more, or fewer than 8 rounds: residual errors; 0.5 with up to 16 rounds converges.

## Bit loss on the Poor rows (fixed)

The 3200 and 4800 Poor rows delivered fewer bits than were sent because the receiver ended the burst
at a reinserted preamble. After every 72 frames the standard (Appendix C, mini-probe 72 and the
reinserted mode block) puts known symbols in the stream; the receiver trained the adaptive equaliser
on them and ended the burst when the training error was 0.8 or more. In a deep fade the equaliser cannot train
with the burst still in the input (3200, seed 1, frame 792: input power 0.77 of the preamble's, probe
error 1.8), so the burst "ended" after block 11 of 12. The same count (304,128 bits) came out at 100 s
and at 1 h. The end is now declared only when neither the rest of the preamble nor the mini-probes of
the next three frames fit a direct least-squares channel (fit 0.55, noise alone 0.26).

Two more false ends came from the search for a gap in the recording (`find_slip`), which took noise for
a probe at a timing 18 to 21 symbols away while the real probe was in a fade, and then lost the burst
(runner seeds 102 and 103). The search is now skipped while the input power over the frame is under a fifth of the
preamble's, and a probe that fits at a common offset within the 20 T/2 the equaliser can follow in
both of two consecutive frames is a fade, not a gap.

The turbo gate dropped from 0.02 to 0.006: blocks the hard path decodes at raw BER 0.006 to 0.02 left
5 to 54 errors each (4800, 600 s, seed 1: 102 errors in 8 of 70 blocks; 0 with the lower gate, 25 percent more
receiver time).

## Tried, measured, not kept (9600VL, Poor, 33 dB; runner seeds 101-111, 26 s files)

A block is "bad" when its decoded payload has any error. Baseline: 5 of 36 blocks bad on seeds 100-111.

- Bidirectional first round (forward plus backward, summed or selected by output SNR): round-0
  disagreement 9292 against 9298 of 110592 coded bits. No gain. Alternating the direction each round: worse.
- Channel estimates from posterior means and variances (expected normal equations), instead of
  hard decisions: 5 of 36 bad against 6 with hard decisions, which is noise. Not kept.
- Per-segment channel from the soft decisions within +-32 symbols of its centre: no gain.
- Equaliser-only rounds before the decoder (priors from its own posteriors, damped or not): no gain.
- Extrinsic scale 0.35 and 0.65 on the failing blocks: no gain. Channel re-estimations 0, 2, 5: 0 and 5
  differ from 2 only in which edge block fails.
- Starting the loop again with other settings and keeping the block with the least re-encode
  disagreement: the best of four settings leaves the same 5 of 36 blocks bad.
- Filter regularisation (white floor 0.02 to 1.0 of the noise variance): round-0 disagreement unchanged.

## What limits 9600

Every block has 8 to 9 percent of its coded bits in disagreement after round 0, and the loop converges
only below about 8.5 percent, so blocks near it succeed or fail by chance (about 10 percent of the
blocks fail on seeds 100-111, one seed in 12 almost entirely). The limit is the Doppler: at 60 dB
(no noise) the same blocks fail the same way, and with the fading at 0.6 Hz instead of 1 Hz two seeds
decode every block. So the channel model (one estimate per probe, interpolated
through the frame) is what breaks, not the detector or the noise. Next step: a basis-expansion
estimate of the whole block, with every symbol's soft decision in one banded least-squares solve for the
probe-node channels, instead of the local estimates at each probe from +-32 symbols that assume a
static channel over 40 ms.

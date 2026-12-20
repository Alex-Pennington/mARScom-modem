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
   with less disagreement than the hard path; only blocks the hard path decodes at raw BER >= 0.02 go
   through the loop (`RxConfig::turbo_*`, `appc_rx --turbo N`, 0 = hard path only).

## What did not work (appc_sim, 9600VL, poor, 33 dB)

- Parallel soft cancellation (Tuchler) from a linear first round: linear MMSE leaves 15 percent coded-bit
  errors; the decoder returns nothing and the loop diverges.
- Cancelling only the passed symbols while the filter assumed the ones ahead known: worse with good priors.
- Bidirectional first round (forward plus backward, summed LLRs), and damping of the priors: no gain.
- Max-log scale 0.75 or more, or fewer than 8 rounds: residual errors; 0.5 with up to 16 rounds converges.

## Open

On the conformance channel (m110d_chan, seed 1) about a quarter of the 9600 blocks do not bootstrap:
round 0 leaves about 8.5 percent of the coded bits in disagreement, and the loop converges only below
about 8.5 percent. A stronger first round (soft-output M-algorithm) or longer-range channel tracking is
the next step.

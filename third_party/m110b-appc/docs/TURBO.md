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

## Block-wide channel estimate (round 3): built, measured, no gain, off by default

`src/chanest.*`, `SplineChannel` / `fit_spline_channel`, `appc_rx --turbo-block-chan` (experimental).
Design: every tap of the T/2 impulse response is a uniform cubic B-spline in time over a run of frames
(a knot every 144 symbols, 60 ms; the fading of Tables C-XVI/C-XVII keeps the Doppler spectrum inside
about +-2 Hz, and a cubic spline with this spacing follows +-1.5 Hz to about -45 dB). One regularised
least-squares fit over every symbol of the run, solved by a banded Cholesky (bandwidth 4 x 29 taps;
about 0.3 s per 8.6 s block): the known symbols exactly (the 31-symbol mini-probe after each 256-symbol
data frame, and the preamble, Appendix C section C.5), the data symbols by their posterior mean and
variance (expected normal equations: mean regressors plus the variance on the diagonal). A run is the
frames whose timing reference stays within 3 T/2 samples of the first (the reference follows the
stronger path and walks 10 or more samples inside a block). The spline replaces the per-probe
estimates (+-32 neighbours, static over 40 ms) in the loop's re-estimations. Unit test
(`test_spline_channel`): a synthetic two-path channel (paths 4.8 symbols apart, gains drifting inside
+-1.5 Hz, 40 dB SNR) is followed to 1.7 percent relative tap error with every symbol known, and to 14
percent with the mini-probes known and the data given as soft decisions 2 percent wrong.

Measurement, 9600VL Poor 33 dB, runner channel seeds 100-111, 26 s files, 48 blocks, a block is bad
when its payload has any error:

| Receiver | bad blocks |
|---|---|
| default (round 2) | 6 of 48 |
| `--turbo-block-chan --turbo-reest 8` (spline fitted to the loop's soft decisions) | 34 of 48 |
| spline from the first round, data as zero-mean noise (mini-probes only) | round-0 disagreement 10.3k against 8.8k coded bits of 110592 (seed 105, block 0) |
| spline, repeated equalise-and-refit before the decoder (up to 6 times) | stays at 9.2 to 11.4k, no convergence |

The estimator fits the data well when the symbols are right and fails when they are not: the fit from
the equaliser's decisions, 25 to 30 percent of them wrong at round 0, is biased, and a better channel
needs better decisions, which need a better channel.

### Genie measurements (what limits 9600)

A test hook (not committed) replaced the data decisions by the transmitted symbols before the first
round (seed 105, block 0..3, 9600VL, 33 dB; round-0 coded-bit disagreement of 110592):

| Channel given to the equaliser | block 0 | block 1 | block 3 |
|---|---|---|---|
| default estimator, own decisions | 8881 | 8828 | 7901 |
| default estimator, true symbols as decisions | 8784 | 8329 | 7548 |
| spline, true symbols, 32-symbol segments | 6678 | 9384 | 6849 |
| spline, true symbols, 8-symbol segments | 2333 | 3354 | 2089 |
| spline, true symbols, 4-symbol segments | 1984 | 3346 | 1845 |

The spline with the true symbols reproduces the received samples to the noise floor (residual variance
0.0005 per sample at 33 dB), so it is the channel to within the noise. Reading:
1. With the true symbols the old estimator does not improve (8881 to 8784): the limit there is not
   the decisions it is fitted to but its model (static snapshot at each probe, interpolated).
2. A channel exact to the noise floor, held static over 32 symbols, still leaves 6.7 to 9.4k. The same
   channel resolved every 8 symbols leaves 2.1 to 3.4k, a third. The loop converges from 2 to 3k
   and not reliably from 9 to 10k. So both the channel's variation inside 32 symbols (13 ms; near a
   fade the taps change by more than their own size) and the accuracy of the estimate set round 0.
3. Neither is reachable without good decisions: resolving the old estimates to 8 symbols leaves
   round 0 at 8.5k (5 of 48 blocks bad against 6), and every decision-directed fit tried stays at 8 to 11k.
   The gap is the chicken and egg of decisions and channel at round 0, not the equaliser's structure
   (given the channel and the symbols the same equaliser gets to 2k), and not noise (60 dB is the same).
4. One block of seed 105 (block 2) stays at 9.5k even with true symbols and the spline: its frames 20-29
   have a model residual 70 times the noise floor, a stretch the spline does not follow (frames of
   a deep fade where the timing reference walks). Unexplained.

What would help is a first-round channel that is good without decisions, i.e. a tracker that uses the
probes at about -10 dB error (the Bayesian fit above reaches that and is no better than the existing
estimate), or decisions made reliable by something other than the channel (a longer start-up: for
instance running the loop on the frames after a clean one first and handing the channel backwards).

## 110B 4800VL seed 3 (5241 errors at 600 s)

One block, block 6 of 69 (hard raw BER 0.097, a deep fade at 4800/8-PSK): round 0 leaves 5237 of 55296
coded bits disagreeing (9.5 percent), the loop stalls at 4.8k and the block is decoded wrongly; the
other 68 blocks are clean. Same mechanism as 9600: a block that round 0 leaves above about 8.5 percent
does not bootstrap.

## What limits 9600

Every block has 8 to 9 percent of its coded bits in disagreement after round 0, and the loop converges
only below about 8.5 percent, so blocks near it succeed or fail by chance (about 10 percent of the
blocks fail on seeds 100-111, one seed in 12 almost entirely). The limit is the Doppler: at 60 dB
(no noise) the same blocks fail the same way, and with the fading at 0.6 Hz instead of 1 Hz two seeds
decode every block. The channel model within a block is therefore part of it, and the genie measurements
above say how much: with the true symbols a block-wide channel resolves round 0 to a third of its
disagreement, but no estimate fitted to the receiver's own decisions got there (round 3). The
question that is left is how to make round 0's decisions good enough to fit a channel to, not the
estimator.

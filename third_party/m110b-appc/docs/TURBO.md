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
   In every round the variance behind an LLR is the symbol's own ("Feedback errors" below).
4. Channel re-estimation: from rounds 0, 1 and 3 the decisions (equaliser plus prior LLRs) replace the
   hard path's in the probe-anchored least-squares estimates, then the segment channels are rebuilt.
   With the parametric channel (default, "Round 5") steps 1 and 3 use a two-path model fitted to the
   mini-probes in place of the 29-tap estimates, and step 4 leaves those blocks' channel alone.
5. Up to 16 rounds, stop when the decoded block is unchanged. The block is used when it re-encodes
   with less disagreement than the hard path; only blocks the hard path decodes at raw BER >= 0.006 go
   through the loop (`RxConfig::turbo_*`, `appc_rx --turbo N`, 0 = hard path only).

## Feedback errors (conformance issue 62)

MIL-STD-188-110B Appendix C and 110D govern the signal and the pass lines. No standard governs the turbo
loop: the equaliser, its soft values and the schedule are the receiver's own design.

**Cause.** The equaliser feeds the symbols it has passed back through taps that are close to 1 on two
equal paths, so a wrong symbol disturbs the one 4.8 symbols later, and so on: an error run. One variance per segment
went with every output of the segment. It was designed from the posterior variance the constellation
leaves on average at that output SNR, which describes a receiver whose feedback is as good as the
model says. In an error run it is not, and the wrong bits left the equaliser with LLRs at the clip of 30. The
decoder believed them, and its extrinsic made good frames worse in the next round.

**Measurement.** 9600VL Poor, 3 dB under the row's SNR, seeds 301 and 302, 20 blocks, first pass without
priors: squared error of the output against the sent symbols, over the variance the equaliser claims.

| Designed output SNR | sent symbols fed back | own decisions fed back |
|---|---|---|
| 14 dB | 0.58 | 3.5 |
| 18 dB | 0.72 | 15 |
| 20 dB | 0.81 | 43 |
| 22 dB | 0.87 | 29 |
| 24 dB | 0.89 | 3.6 |
| 27 dB and up | 0.9 | 1.0 |

With the sent symbols fed back the claim holds at every SNR, so the channel, the noise and the residual
interference are accounted for and the feedback errors are what is missing. In the frames with the most
errors 20 percent of the bits at the clip were wrong.

**Rule.** The posterior variance of every symbol fed back is kept, and the variance of an output is the
designed one plus the sum over the taps of |b_m|^2 (v_m - vbar_m): v_m the variance left in the symbol
behind tap m, vbar_m the mean the filter was designed with. Symbols ahead count with their prior variance in the
same way. The sum is used for the LLRs and for the symbol's own posterior, so doubt travels along an error
run as the errors do. The filter of a segment takes the symbols of earlier segments at the variance they
were left with. An output reports at least 0.2 of the designed variance; that floor is
chosen, not fitted. The rule has no other constant.

**What remains.** Actual over claimed variance by claimed SNR, 9600VL Poor, 5 dB under the row's SNR,
seed 330 (not used to choose anything), 12 blocks:

| Claimed SNR | first pass, before | first pass, now | with priors, before | with priors, now |
|---|---|---|---|---|
| 8 dB | 1.5 | 1.2 | 1.4 | 0.9 |
| 12 dB | 3.0 | 2.0 | 1.9 | 0.9 |
| 14 dB | 3.9 | 4.6 | 2.1 | 1.1 |
| 16 dB | 5.1 | 6.2 | 2.3 | 2.2 |
| 18 dB | 20 | 5.3 | 5.3 | 1.9 |
| 20 dB | 35 | 4.8 | 15 | 1.6 |
| 22 dB | 24 | 2.7 | 21 | 1.3 |
| 24 dB | 7.2 | 1.0 | 25 | 1.2 |
| 26 dB | 1.4 | 1.0 | 2.2 | 1.1 |
| 28 dB | 1.3 | 1.0 | 1.5 | 1.1 |

The first pass still claims too little between about 12 and 22 dB. The rule adds variances; the errors of a
run are correlated, which is the likely reason (not isolated). A larger weight on the feedback term (1.5, 2,
3) and a small coherent sum saved up to about two rounds a block at 7 to 8 dB under the row's SNR, and the
blocks lost stayed the same to within one: not kept, so that no constant is fitted. Redesigning a segment's filter from the variance
measured in it gave nothing more. The max-log extrinsic is too large as well (12.5 is worth about 1 to
1.6 after the first round); with the honest input the scales 0.35 and 0.7 are no better than 0.5.

**Result.** The turbo loop replayed on stored block states, Poor channel, 300 s a seed, every full block
counted (hard: lost, or more than 8 rounds with both runs of a block together):

| Rate | under the row's SNR | seeds | blocks | lost before, now | hard before, now |
|---|---|---|---|---|---|
| 9600VL | 3 dB | 321-340 | 680 | 2, 0 | 94, 0 |
| 9600VL | 5 dB | 313-315 | 102 | 3, 0 | 47, 0 |
| 8000VL | 3 dB | 321-326 | 204 | 0, 0 | 0, 0 |
| 6400VL | 3 dB | 321-326 | 204 | 0, 0 | 2, 0 |
| 4800VL | 3 dB | 321-326 | 203 | 0, 0 | 0, 0 |
| 3200VL | 3 dB | 321-326 | 204 | 0, 0 | 0, 0 |

No block got worse. The loop's CPU time per 9600VL block at 3 dB under fell from 4.25 to 2.55 s. Real
receiver, 110D-C-9600VL-poor, seed 113, 1,200 s: 0 errors on the file and the stream path; the row allows
115. `test_feedback_error_variance` checks the rule on exact channels: 4.7 percent of the bits at the clip
wrong with one variance per segment, 0.6 percent now.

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
other 68 blocks are clean. Round 3 read this as the 9600 mechanism (a block that round 0 leaves above about
8.5 percent does not bootstrap). Round 4 corrects it: the row passes (0 errors) with the second pass's own
timing reference, so the block was the reference walk, not the bootstrap.

## Round 4: timing reference, bootstrap experiments, and the 110D failures

### The 110D failures below 9600 were not the bootstrap (fixed)

Diagnosed on the runner files (`tools/turbo_bench.py`: per-block payload errors, round-0 and final
re-encode disagreement; 600 s, channel seeds as in the table).

- **110D 3200 seed 3 (13,373 errors) and 4800 seed 3 (490):** one block each (block 36 of 70, block 30
  of 70), plus 7 errors in block 29 at 3200. In both the second pass's timing reference had walked 10 to
  20 T/2 samples (to -21 and -17; the first pass follows the stronger path and drifts when a fade wipes
  its probes out). The channel window is +-14 samples around the reference. With the reference 4 or more
  samples off the energy's centre the window cuts one path off: the energy of the probe estimate sits in
  the outermost 5 taps (12 of 14 at one probe at 4800), the fit explains none of the cut path, and the
  fit's noise estimate comes out at the received power (nvar 17 against 0.2 at 3200; 8 against 0.05 at
  4800, for 14 and 20 probes in a row). The equaliser then designs for noise 100 times the real one and the
  block's LLRs carry nothing. The loop never saw a channel to bootstrap from. Fix: the second pass keeps
  its own reference (`RxConfig::recentre`, default 3): carried from the previous frame and moved to the
  centroid of the channel estimate, at most 3 samples a frame, when the centroid is 3 or more samples off.
  A frame that slipped takes the first pass's. Result: 4800 seed 3 0 errors, 3200 seed 3 0 errors (before
  13,373 and 490). The first attempt (shift each frame from the first pass's reference, up to 10 samples)
  left 456 errors at 3200: the first pass's reference was itself 20 samples off for 15 frames, and a
  centroid taken from a garbage estimate ran away; carrying the second pass's own reference fixed that.
- **110D 8000 seed 1 (99,859 errors) is not a decoding failure:** 99,840 of them are bits never delivered.
  The first pass diverged for about 35 frames (probe error 15 to 37, timing reference 13 samples from where it
  had been) and the burst ended as `signal_lost` at 595.07 s, 5 s early. The end checks look for the next
  probes within +-10 samples of the first pass's reference; with the reference 13 off they found
  nothing. Widened to +-20 (`kEndSearch`); the burst now ends at EOM with all 600,000 bytes. The other 19
  errors were 6, 7 and 6 in three blocks, gone with the same change. Noise-only controls in `appc_test` still pass.

### The 70-times block of round 3 is not the simulator

Seed 105, block 2, frames 20-29 (global frames 164-173, t = 20.0 to 21.1 s after a 0.43 s lead):
the simulator's path gains were generated again from the same seed (`appe::fading_gains`, streams 100 and
101) and compared with the receiver. Over all 364 probe estimates of the file the log of the estimated tap
energy against the log of the simulator's |g0|^2 + |g1|^2 correlates at 0.978 (best lead 0.43 s), so the
receiver sees the simulator's channel. In that stretch path 0 falls from 0.9 to 0.09 in amplitude over
1 s with its phase turning 1.1 rad, path 1 sits at 0.2 to 0.4 with phase swings of 1 rad in 100 ms near its
own null, and the two cross at 20.0 s. A 60 ms-knot cubic spline fitted to the simulator's own gains in that
window leaves -44 to -50 dB (the printed gains are rounded to 0.01, so that is the floor of the check), so
the spline can represent the true channel: the stretch is ordinary Rayleigh behaviour near two
nulls, not a simulator artifact, and the 70-fold residual is the receiver's model (timing reference
moving through -9 to -12 in that block) and was not traced further.

### Bootstrap experiments (9600VL Poor 33 dB, runner seeds 100-111, 35 s files, 5 blocks each, 60 blocks)

Baseline for this round: 7 of 60 blocks bad (seed 105 blocks 0 and 2, seed 107 blocks 0 to 2 and 4);
round-0 disagreement 2.1k to 10.2k of 110592; the blocks above about 9.3k fail more often than not.

| Change, alone | Bad blocks | Round 0 |
|---|---|---|
| second pass's own timing reference (the fix above; no change expected, 110D only) | 5 of 60 | same |
| equaliser segments of 8 symbols instead of 32 (default estimator) | 6 of 60 | within 200 of baseline everywhere |
| `--turbo-block-chan --turbo-reest 8` (spline, soft decisions) | 21 of 35 blocks on seeds 100-106 (stopped there) | 8.3k to 10.1k |
| same, data symbols more than 24 from a probe given no weight, the window grown by 24 each re-estimate (bootstrap from the symbols next to probes) | 22 of 25 blocks on seeds 100-104 (stopped there) | 10.2k to 10.4k in every block |

- Segments of 8 symbols: with the per-probe estimates the finer time grid changes nothing, because
  the genie's gain at 8 symbols (2.3k) needs the exact channel and the estimates are not. Round-0
  disagreement matches the 32-symbol one to within 200 in all 60 blocks.
- Bootstrap from the symbols near the mini-probes: the result equals the probes-only spline of
  round 3 (10.3k): the decisions within 24 symbols of a probe add nothing the probes did not give, and
  the weight lost on the others makes it worse than the soft fit. At round 0 there is no stretch of
  decisions reliable enough to fit a channel to.
- Not built: per-symbol RLS/Kalman tracking driven by the soft decisions, and frame ordering by
  reliability. The first is the same least-squares problem as the spline (same data, same bias at round 0, with
  a model that forgets) and the spline measured worse than the per-probe estimate; the second has nothing to
  order, because every frame is equalised between two mini-probes of known symbols and
  shares nothing with its neighbours except the channel prior.
- Conformance at 600 s after this round: 28 of 30 pass; the two failures are 110B and 110D 9600 seed 1.
- 9600 Poor is therefore at the limit of this receiver family, as it stands: the block's decisions
  and its channel need each other and no change measured here gives round 0 enough of either. A further
  design would have to change the first round itself, e.g. a joint channel-and-data search over the two
  paths' parameters (two complex gains with a delay, a model with 4 unknowns per probe in place of 29
  taps, which makes the probe-only fit far less noisy than a 29-tap LS), not another estimator on the same taps.

## Round 5: parametric two-path channel for the loop (`--turbo-param`, on by default)

Round 4 ended with the design that was left: change the first round, a model with a few unknowns per
instant in place of 29 taps. `src/paramchan.*`, used by `SecondPass::turbo_block` for every channel the
equaliser sees (round 0 and the later rounds alike: the parametric channel is fitted to the known symbols
only and not re-estimated from decisions, so the chicken and egg of round 4 does not arise).

### The model

- **Channel.** The T/2 response of the window the receiver already uses is
  g[i] = sum over the two paths p of a_p(k) P(i - kG + base - D_p), i = 0..28, with P the raised cosine of
  the transmit and receive root-raised-cosine filters (rolloff 0.35, `rc_pulse`; P(0) = 1), a_p(k) the complex
  gain of path p at symbol k and D_p its delay in T/2 samples (n - 2k, absolute, so the receiver's timing
  reference only moves the window). Two complex gains and two real delays per instant.
- **Delays.** Variable projection over windows of 24 mini-probes (about 3 s) of the 31 known symbols
  after each 256-symbol frame (MIL-STD-188-110B Appendix C section C.5, SPEC-NOTES), plus the last 40
  symbols of the preamble at the start of a burst. For a pair of delays the gains of every probe are two
  complex linear unknowns (equations only where the pulse support of both paths, +-4 symbols, lies inside the
  known run: about 36 T/2 samples per probe); the residual of the pair is searched on a 1-sample grid over
  the window of the receiver (reference +-11 samples, walking with the reference), then by a pattern search
  to 0.03 sample. The next window starts from the last one and keeps it unless the grid finds a pair that is
  2 percent better. The delays are interpolated linearly between window centres.
- **Gains between the probes.** A Gaussian process per path with the Watterson Doppler model (Gaussian
  Doppler power spectrum of standard deviation sigma_f about a mean shift f0, MIL-STD-188-110B Appendix C section C.6,
  ITU-R F.520): covariance P exp(-2 pi^2 sigma_f^2 tau^2) exp(j 2 pi f0 tau). The posterior mean given the probe
  gains is what a Kalman smoother with that process model returns; it is used here because it handles the
  uneven probe spacing (a gap, the preamble) and gives the posterior variance directly. P is the mean power
  of the probes' gains less their noise; f0 comes from the phase of the lag-one products between probes;
  sigma_f (seven values from 0.1 to 2.8 Hz) and a noise scale (1, 2.5, 6) maximise the marginal likelihood of
  both paths' probe gains, f0 against 0. Nothing is taken from the simulator: the delays, f0, sigma_f and the
  noise come from the signal. (On the runner channel it finds sigma 0.6 Hz, f0 0.1 to 1.3 Hz and delays 9.5 T/2
  apart, the 4.8 symbols of Table C-XVII; the estimate of f0 is the receiver's residual frequency offset.)
- **To the equaliser.** Taps at the centre of every `--turbo-param-seg` symbols (default 8; the equaliser
  design is per segment), noise variance = the window's residual variance plus the posterior variance of the
  gains times the symbol power (the interpolation error between probes). The fit's noise estimate is
  0.0002 to 0.0014 against 0.006 to 0.02 for the 29-tap estimates on the same blocks (their decisions are
  25 to 30 percent wrong at round 0), the noise floor at 33 dB being about 0.0008.
- **Fit per block:** over the block's frames and 8 either side, in runs broken at a frame the first pass
  marked as slipped (a gap in the recording moves n - 2k, so the delays are not carried across it).

### When the model is wrong

- **A third path, or a path outside the window.** The residual of the fit shows it: in `test_param_channel`
  (33 dB, paths 1 and 0.8) a third path of amplitude 0.6 at 5 T/2 raises the residual variance from 1.1e-3
  to 0.22, and a second path at 22 T/2 (search range -6..16) to 0.40; the taps are then wrong by 43 and 19
  percent. The receiver compares the fit's noise estimate with the median of the 29-tap estimates over the
  same frames and uses the 29-tap channel for the run when the fit's is more than 2 times larger
  (`turbo_param_nvar_max`; the case needs the 29-tap estimate to be better than that, which on a Poor
  channel it is not, and it is on a genuine third path). A stretch the model cannot see in the probes (a
  fade or a path change inside a frame) is caught later: a block whose loop ends with more than 1 percent
  of its coded bits disagreeing is run again with the 29-tap estimates from the state it started in, and the
  better of the two is kept (`turbo_param_retry`; the cost is only the second loop on that block). That
  rule was added after the first 30-run table failed one block (110D 9600 seed 2, block 8: the fit's residual
  was at the noise floor, round 0 left 7874 bits, the loop stayed at 8.4k; the 29-tap run decodes it).
- **Paths closer than about one T/2 sample,** or a one-path channel: the two columns are nearly
  parallel and the gains are solved with a ridge (1e-3 of the mean diagonal), so the sum is right and the
  split between the paths is not; the taps are still right.
- **Doppler spread much wider than the model's grid (2.8 Hz)** is fitted with 2.8 Hz, which the probes
  (8.3 per second) cannot resolve anyway; the 29-tap estimates would not either.
- **Limits not tested:** more than two paths on air, probes not at the standard spacing, a Doppler shift
  differing between the paths (one f0 for both).

### Measurement (9600VL Poor 33 dB, runner channel seeds 100-111, 35 s files, 5 blocks each, 60 blocks)

| Receiver | bad blocks | round-0 disagreement of 110592 coded bits (mean, median, max) | after the loop (max) |
|---|---|---|---|
| round 4 (29 taps) | 5 of 60 | 6973, 7318, 9382 | 9394 |
| `--turbo-param`, 8-symbol segments | 0 of 60 | 1379, 1133, 4802 | 237 |
| `--turbo-param-seg 16` (seeds 100-105 only) | 0 of 30 | about 1.2x of the 8-symbol values | 145 |

The 4.8-symbol-spaced two-path channel is described by 4 real numbers per instant to within the noise:
round 0 starts from the disagreement the genie measurements gave for the exact channel at 8 symbols
(2.1 to 3.4k), without any decisions. This is the model the round-3 and round-4 conclusions asked for;
the limit of that family was the 29-tap estimate, not the equaliser or the decoder. Cost: the equaliser design is
per segment, so 8-symbol segments are 4 times the designs of 32 (3200 Poor, 120 s file: 6.6 s with the 29-tap
channel, 9.4 s with the parametric fit at 32-symbol segments, 19.3 s at 8, 12.7 s at 16); the fit itself is
about 0.02 s per signal second.

## A Doppler sweep's reversal (conformance issue 55)

Row 110B-C-9600VL-doppler-sweep (110B C.6.4) had 730 errors on the file path and 1,284 on the stream
path where 345 are allowed, all bits delivered. At a reversal the sweep's rate steps by 7 Hz/s and the
carrier loop, which is causal, lags it by 1 to 3 Hz for about 3 s: the channel turns up to 135 degrees
from one mini-probe to the next. The first pass's equaliser follows that (symbol MSE 0.009); the second
pass did not (0.002 rising to 0.30). It fitted each channel estimate over 40 ms as if the channel held
still, and its cubic interpolation took the complex taps straight across the turn, where the linear one
already takes the common turn out.

Fix, for a turn that looks like a carrier's (over 0.35 rad with the taps' coherence 0.95 or more): an
estimate that turned that far from the one before is fitted again with the rotation taken out of its
window, and where all three gaps of the cubic turn that way, the same way round, the cubic takes the
turn out, interpolates the taps and the turn apart and puts it back. Without the coherence test the
+75 Hz shift row on the poor channel lost margin (mean block raw BER 0.0011 to 0.0022): fading
turns the taps too, and changes their shape while it does. The clause governs the signal and the pass line, not how a receiver
does this. The carrier loop is unchanged.

## The EOM and the choice between the two passes (modem issue 66)

The receiver keeps the second pass when it alone found the EOM, or when both or neither did and its
worst block raw BER is no higher than the first pass's. No standard governs that choice. It trusts an
EOM, so what counts as one matters.

Row 110D-C-9600VL-poor, seeds 109 and 112, and 110D-C-4800VL-poor, seed 107 (1,200 s, file path): the
32-bit pattern turned up in the noise a first pass delivered. The receiver stopped reading frames there
and kept that pass over a second pass that decoded. In the full first-pass output of seeds 109 and 112
the bits are wrong half the time; seed 107's was partly right (bit errors 0.04 to 0.50 a block). In all
three, ones are 0.50, near matches at 3 to 7 bit errors come at the rate chance gives, and the three
matches sit at unrelated places in their blocks. Why the exact pattern came up as often as it did is
not explained.

MIL-STD-188-110D C.5.4.3 puts zeros after the EOM to the end of its input data block. A match is now the
EOM only if at most a quarter of the bits there are ones (`find_eom`), in either pass, at any rate and
interleaver. A block that decoded has none; noise has half. A match the check refuses neither ends the
burst nor counts for a pass. A fill of a few bits, or none, says little, and such a match is taken: the
pattern has to fall on the last bits of a block for that.

A real EOM in a block that only partly decoded can be refused. Row 110D-C-4800VL-poor, seed 101 (300 s):
the first pass had the 32 bits right and 40 percent ones in the fill. The second pass found it, and the
output is unchanged. Where neither pass finds it, the message ends with the signal and the bytes after
the EOM are delivered too.

## Telling a fade from the end of a burst (conformance issue 54)

110B C.5.4.5 returns the modem to acquisition on EOM, on command, after a stated number of blocks and
when it transmits. Loss of signal is not listed and no clause says how to detect it, so the rule is the
receiver's own.

Row 110B-C-3200VL-poor ended 21 percent into 18,000 s with no EOM and no errors up to there. Two
faults, both reproduced on 600 s windows of that channel with the run's preamble level carried in:

1. The first pass scales the input by the level of the 184 sync symbols (38 ms) for the whole burst,
   and its RLS constants are not scale free. A preamble sent into a fade leaves it mis-scaled, and it can
   diverge: the phase loop winds up (-0.7 rad a symbol) and the timing reference walks 32 samples off,
   outside what the end checks search. It never came back by itself.
2. Twelve bad probes at full power ended the burst on a fit of those same twelve probes (0.37 to 0.39
   against 0.40), with nothing looked at ahead.

Fix: every twelfth bad probe in a row puts the equaliser back as the last probe that trained well left
it; and no end is declared (`signal_lost`, by any of the three routes) while two mini-probes of three in a
row, within the next superframe, fit at 0.55 or more on the burst's frame timing. A burst that did stop
is declared lost once the next superframe shows nothing; a live stream waits up to 8.64 s of audio for
that. The input scaling is unchanged.

## Carrier tracking and the Doppler rows (conformance issue 30)

Rows: 110B and 110D 9600VL on the two-path Watterson channel (0 and 2 ms, 1 Hz fading, 30 dB) with a
frequency offset of +-75 Hz (110B Appendix C test table, clause C.6.3, p. 112: "acquire and maintain
synchronization for at least 5 minutes"; the JITC procedure adds the 2047 pattern), and the 9600VL
Doppler sweep (clause C.6.4, p. 113: a +-75 Hz triangle at 3.5 Hz/s on AWGN, 24 dB, BER 1e-5).
Neither clause says how a receiver follows the carrier; the receiver design below is its own.

Three causes, found on tuning seeds 100 and up:

1. **Signal-lost check past a reinserted mode block** (not the offset; seed 108 fails the same on the
   no-offset Poor row). After a deep fade the check looks for the next three mini-probes, at the
   287-symbol frame spacing. Every 72nd frame ends in the reinserted mode block (103 symbols, 72 more
   than a mini-probe), so with that frame inside the three, the probes after it were looked for 72
   symbols early: one of three fitted, and a burst in a fade was declared lost 112 s into the signal.
   The positions now add the 72 symbols from the frame that ends in the block on
   (`test_fade_is_not_end_or_gap`, third case).
2. **Frequency estimate.** The preamble's 184 sync symbols (38 ms) put the carrier to a few Hz on a
   fading channel: seed 107 estimated -76.47 Hz for -75.00. The first pass's phase loop absorbs it, but the
   second pass interpolates the channel between probes 120 ms apart (cubic, and the parametric
   model's Gaussian Doppler spectrum): a 1.5 Hz rotation on top of 1 Hz fading takes the spectrum to
   3 Hz and past what 8.4 probes a second sample. Blocks failed at raw BER 0.08 (the floor of a
   decode that did not converge). Handed the exact -75.0 Hz, the same blocks decode at 0.001 and the
   receiver takes 36 s of 60 s of signal instead of 56.
3. **A sweeping carrier** (3.5 Hz/s = 0.4 Hz a frame) takes the first pass's phase loop out of lock
   inside five frames (phase 6 rad by frame 9), the probes then name another mode, and the burst is
   decoded as 4800US: 97 percent of the bits wrong.

Fix (`appc_rx.cpp`, "Carrier tracker"): after every mini-probe the 13 channel taps are fitted
directly on the known symbols (`probe_fit`, independent of the equaliser); the tap rotation between two
consecutive probes (both fits explaining 0.8 or more, tap coherence 0.5 or more) is the residual
frequency e, and a second-order loop (frequency gain g1, sweep gain g2 per frame; 0.5 and 0.0625 for the
first 24 measurements, then 0.3 and 0.0225, critically damped) retunes a quadratic carrier phase
(frequency and sweep) for every sample not yet used. The 2-sps stream is now built frame by frame in
every mode (it was built whole for a file), so that the correction reaches the samples ahead; samples
already built from the retune point on are rebuilt, about 850 symbols a frame.
`--no-carrier-track` keeps the preamble's carrier. On the sweep the loop reads 3.47 Hz/s after 20
frames (3.5 sent). On fading the measurement scatters 0.3 Hz rms whatever the tap coherence (the
fading itself), so the gains are a compromise: 0.2/0.01 followed the sweep's reversals badly (blocks
at raw BER 0.046 around each, turbo on them), 0.4/0.04 was worse on seed 107's last block (0.0124
against 0.002); 0.3/0.0225 does both. A variable gain keyed to the measurement scatter was tried and
left a floor of 0.001 against 0.0002 on the clean sweep for no reason found; not kept.

Further guards the seed-1 rows needed (each cost a block or the burst end before it was added): probes
whose taps hold under 0.35 of their running mean energy are not used (a 1.5 Hz rotation measured in a
fade was read as carrier error); one measurement acts on at most 0.8 Hz after the warm-up, the limit
doubling (up to 4x) with each limited measurement of the same sign in a row, so that a fade's one or two
are kept out and a sweep's reversal (the same error frame after frame) is followed; the taps are fitted
at the timing, within +-8 T/2 of the equaliser's reference, where they explain the probe best (the
reference can sit on one path, 4.8 symbols from the other, and the 13 taps hold +-3 symbols); and after 16
frames the burst is decoded again from its start with the frequency and sweep the loop settled on
(`carrier_preroll`), so that the first block has the carrier too (seed 107 block 0: 0.0053 to 0.0002).

Results, seed 1 (conformance seed; tuning used seeds 100 and up), `conformance/run_line.py ROW --chan-seed 1`,
one row at a time on a shared host, `taskset -c 0-3`:

| Row | length | errors | EOM | rx s per signal s |
|---|---|---|---|---|
| 110B-C-9600VL-doppler-shift-p75 | 303 s | 0 / 2,880,000 | yes | 0.79 |
| 110B-C-9600VL-doppler-shift-m75 | 303 s | 0 / 2,880,000 | yes | 0.85 |
| 110D-C-9600VL-doppler-shift-p75, -m75 | 303 s | 0 / 2,880,000 each (one commit earlier; rerun at the tip pending) | yes | |
| 110B-C-9600VL-doppler-sweep, 110D-C-9600VL-doppler-sweep | 605 s | 0 / 5,760,000 each | yes | |
| 110B-C-9600VL-poor | 605 s | 0 / 5,760,000 (one commit earlier; rerun at the tip pending) | yes | |

Before: 110B +75 and -75 and 110D -75 failed at seed 1 (508,625 of 2,880,000 bits wrong, no EOM, about
500 s of receiver time for 303 s of signal, 1.65 s per signal second); both sweep rows failed outright.

## What limited 9600 (rounds 3 and 4; Round 5 above removes it)

Every block has 8 to 9 percent of its coded bits in disagreement after round 0, and the loop converges
only below about 8.5 percent, so blocks near it succeed or fail by chance (about 10 percent of the
blocks fail on seeds 100-111, one seed in 12 almost entirely). The limit is the Doppler: at 60 dB
(no noise) the same blocks fail the same way, and with the fading at 0.6 Hz instead of 1 Hz two seeds
decode every block. The channel model within a block is therefore part of it, and the genie measurements
above say how much: with the true symbols a block-wide channel resolves round 0 to a third of its
disagreement, but no estimate fitted to the receiver's own decisions got there (round 3). The
question that is left is how to make round 0's decisions good enough to fit a channel to, not the
estimator.

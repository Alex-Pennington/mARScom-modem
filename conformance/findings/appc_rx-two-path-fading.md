# appc_rx fails on two-path fading at 9600 bps

## Status, 2026-12-25

**The Appendix C Poor rows that this finding names pass. Everything below the rule is the record of the
receiver before the turbo equaliser.** It is kept for the cause and the experiments, and its
statements about what fails or is missing do not hold now. Issue 16 is closed.

What changed: `appc_rx` has a turbo equaliser with a parametric two-path channel, on by default
(`third_party/m110b-appc/docs/TURBO.md`, "Design" and "Round 5"), a fix for the early burst end of the
3200 and 4800 rows ("Bit loss on the Poor rows"; `TURBO.md`, "Telling a fade from the end of a burst"),
and feedback errors counted in its LLRs ("Feedback errors"). No standard governs the turbo loop.

Full-length conformance results, modem commit `6f356975890c8c88e1f98a892c98695283dd6328`
(`conformance/page/summary.md`, "Lines"; records in `conformance/page/segments.md`). Bit errors over
errors allowed. Each line is the sum of 15 independent segments, not one unbroken transmission.

| VL Poor row | 110B file | 110B stream | 110D file | 110D stream | Allowed |
|---|---|---|---|---|---|
| 3200 | 27 | 14 | 12 | 0 | 576 |
| 4800 | 19 | 15 | 21 | 8 | 864 |
| 6400 | 27 | 22 | 40 | 0 | 1152 |
| 8000 | 0 | 0 | 0 | 0 | 1440 |
| 9600 | 0 | 0 | 0 | 0 | 1728 |

One unbroken full-length Poor run is recorded, 110B 3200VL on the file path: 5 errors, 576 allowed,
EOM found (`summary.md`, "Unbroken full-length runs").

Earlier 600 s results (`third_party/m110b-appc/docs/RESULTS.md`, "Appendix C Poor rows on the
conformance runner" and "Appendix C Poor rows with the parametric channel"): 28 of 30 runs pass with
the round 4 receiver, and 30 of 30 with 0 errors with the round 5 receiver. These are short runs, which
prove nothing about a row (`conformance/README.md`, "Run one line").

Short and long interleavers, held-out set 2, receiver of 2026-12-25 (`RESULTS.md`, "Against the
standard's Table 17" and "Known misses"; these are whole-burst exact rates, not BER): on the poor
channel, at the first measured SNR above the published figure, 98 percent or more of bursts are exact
at 3200, 4800, 6400 and 8000, and 9600L at 27 dB. 9600S is exact in 82 percent at 27 dB and 99 percent
at 33 dB. 29 of 2000 poor-channel bursts at 27 to 33 dB are not exact.

Limits and what is not measured:

- No full-length result is committed for the receiver changes after `6f35697` (PRs 81 and 82). PR 81
  reports x86-64 results unchanged and PR 82 reports delivered bytes unchanged.
- One unbroken full-length run is recorded for the ten Poor rows, at 3200 as above.
- No on-air result: the on-air hours are not started (`summary.md`, "Stage 8 on-air hours").
- The first pass of the turbo equaliser still claims too little variance from about 12 to 22 dB
  claimed SNR (`TURBO.md`, "Feedback errors", "What remains").
- Below the row SNR, blocks are still lost (issue 2, the report of the full pass at this commit).
- The held-out tables have no very long, medium, very short or ultra short interleaver.
- Open, and a separate fault: the mini-probe check does not correct a misread header (issue 65). How
  often a header is misread on the conformance channels is not measured.

---

The record from here on describes the receiver before the turbo equaliser.

Plan Step 4 failure cause. Affects the Appendix C Poor rows (110B and 110D, 3200 to 9600 bps
as far as measured here: 9600 measured, others not).

## Symptom

**Superseded 2026-12-25:** the symptom of the receiver before the turbo equaliser. See "Status".

`run_line.py 110B-C-9600VL-poor --seconds 60`: `appc_rx` finds the burst (504 frames, 497
probes, 0 slips, no erased blocks) but the data is wrong from the first block: BER 0.50 in every
block, 72576 bytes delivered for 72000 sent, `eom` false.

## Experiments (9600VL, 72000 bytes, m110d_chan seed 1, 40 dB unless stated)

| # | Change | Result |
|---|---|---|
| 1 | AWGN 33 dB | 0 errors, EOM |
| 2 | Two paths 2 ms, static, 40 dB | 0 errors, EOM |
| 3 | One path, 1 Hz fading | 0 errors, EOM |
| 4 | Two paths 2 ms, 0.01 Hz | 0 errors, EOM |
| 5 | Two paths 2 ms, 0.1 Hz | BER 0.16, EOM found |
| 6 | Two paths 2 ms, 1 Hz | BER 0.50, no EOM, +576 bytes |
| 7 | Two paths 2 ms, 1 Hz, no noise | BER 0.34, no EOM |
| 8 | Two paths 2 ms, 1 Hz, 33 dB (the row) | BER 0.50 |

Noise is not the cause (6 against 7). Time-varying multipath through 2 ms is. The simulator
output is unclipped (`clipped=0`) and the runner passes appc_rx a WAV at 9600 Hz with no front end.

## Prior results in the repo

`third_party/m110b-appc/docs/RESULTS.md` ("Roughly..." and "Known misses") says 8000 and 9600
"fall well short on moderate and poor (32- and 64-QAM through 2 ms of spread with 1 Hz of
Doppler)" and that `INTEGRATION.md` lists the same limitation. So this is a known modem shortfall,
reproduced here through m110d_chan. The row needs 31 to 33 dB; the repo has no 9600 poor result
at BER 1e-5.

**Superseded 2026-12-25:** the `RESULTS.md` passages quoted above are rewritten since, and the quoted
shortfall is that of the receiver before the turbo equaliser ("Against the standard's Table 17").
The repo has 9600 Poor results at BER 1e-5 ("Status").

## Reproduce

    run_line.py 110B-C-9600VL-poor --seconds 60

## Diagnosis (branch fix/appc-twopath)

**Superseded 2026-12-25:** "No fix is committed" below does not hold. The command above runs the receiver
as it is now, not the one that failed.

No fix is committed: the cause is decision-feedback error propagation in the second pass, and the
cure is a new detector design (below). Each experiment changed one thing. Scratch builds of
`appc_sim` with a custom channel (delay, Doppler spread) and, in a scratch copy only, an oracle
that feeds the transmitted symbols to chosen stages. Poor-channel 9600VL, 12000-byte payloads.

| # | Experiment | Payload BER |
|---|---|---|
| 1 | 2 ms, spread 0.001 / 0.05 / 0.1 Hz, 60 dB | 0 (exact) |
| 2 | 2 ms, spread 0.2 / 0.5 / 1 Hz, 60 dB (no noise) | 0.25 / 0.11 / 0.18 |
| 3 | one path (0 ms), 1 Hz, 60 dB | 0.03 |
| 4 | 0.5 Hz: one-pass / no iterations / 8 iterations / linear interpolation / RLS q 0.001, 0.05 / lambda 0.98 / 14 taps | 0.36 / 0.16 / 0.12 / 0.10 / 0.13, 0.11 / 0.06 / 0.12 (none fixes it) |
| 5 | true symbols given to the second pass's channel estimates only (0.5 / 1 Hz) | 0.014 / 0.12 |
| 6 | true symbols as feedback in the second pass's DFE only (0.5 / 1 Hz, 60, 40, 33 dB) | 0 / 0 (exact on seeds that detect) |
| 7 | feedback from the previous pass's decisions instead of its own | 0.33 / 0.40 (worse) |
| 8 | linear MMSE equaliser (no feedback) | 0.41 |
| 9 | M-algorithm survivor search in the second pass, 1 Hz, 33 dB: M = 1 / 4 / 16 / 64 / 256 | 0.17 / 0.05 / 0.06 / 0.06 / 0.12 per run, symbol errors 0.25 / 0.19 / 0.18 / 0.15 / 0.14 |

Cause: the channel estimates (CIR from the probes plus first-pass decisions, cubic interpolation)
are good enough; with true past symbols the second pass decodes with no error (row 6, symbol errors
about 5 percent, which the code absorbs). The second pass's own hard decisions are fed back through
post-cursor taps of magnitude 0.5 to 1 (two paths of similar strength at 4.8 symbols), so one wrong
64-QAM decision makes the next ones wrong. Symbol error rate rises along each 256-symbol frame
(0.19 in the first 32 symbols to 0.34 in the last) and resets at each mini-probe. That is 0.25 to
0.30 against 0.05 with correct feedback. A linear equaliser cannot do it (two similar paths put 12
nulls in 3 kHz). More survivors in a symbol-level search help only slowly.

Design needed: turbo equalisation. **(Superseded 2026-12-25: built, `TURBO.md`, "Design".)** A soft-in soft-out equaliser (MMSE with soft interference
cancellation, per-segment filters as now) in a loop with a soft-output decoder (max-log BCJR for the
tail-biting punctured K=7 code; the present decoder gives hard bits only) over each interleaver
block, re-estimating the channel from the decoded symbols between rounds. The first round must
start from the M-algorithm or DFE output above. It needs a new decoder and a new equaliser stage,
not a change to the present one, and needs the conformance runner to confirm that it converges at
33 dB.

Row results with the receiver as it stands **(superseded 2026-12-25: the receiver before the turbo equaliser; the rows pass now, see "Status")** (110B and 110D Appendix C Poor, 3200 to 9600 bps, seeds 1/1, runner
`--seconds 3600`; Table C-XVII / D pass line 1e-5): all ten rows fail. Errors / bits (pass line):
110B 3200 11365847/11520000 (115), 4800 17197056/17280000 (172), 6400 577412/23040000 (230), 8000
23166138/28800000 (288), 9600 25766737/34560000 (345); 110D 3200 11215874/11520000, 4800
11045752/17280000, 6400 20535905/23040000, 8000 20017320/28800000, 9600 24397401/34560000. The
3200 rows deliver only 304128 bits: the receiver ends the burst early in a deep fade (RESULTS.md,
"Known misses"), a second fault that has its own cause. At 60 s, 3200 passes on 110B only; 4800 and
up fail at 30, 8904, 88164 and 229833 errors in 110B.

# M110A receiver study

This branch supplies isolated application builds for the Greybeard cluster intake. It carries no reference modem source or reference binaries. The production integration branch is unchanged.

The unmodified recording receiver, transmitter and current channel tool come from `5c4f4722a19e0683be2f62ba05fc14476335211d`. For the live baseline use `cd6a88d9beb198eaedd1e46adff424537677ac2b`. Its additions report the number of input samples, per-block read and decoder positions, cut, end, forced whole-capture and fallback events on stderr. The station still uses its own scanner, block gates, receiver and Appendix A data delivery.

The study build adds opt-in experiments. Each process gets one value of `M110_STUDY`. It receives no transmitted mode, clean samples, payload or channel truth. The workload always runs stock using separate binaries. Use the cluster workload's manifests and receipt checker for observations.

| Value | Relative to | Change |
|---|---|---|
| `short` | stock | Existing coded MMSE and BCJR on detected 600S, 1200S and 2400S, including the block implementation on the station |
| `one` | short | One pass, no extrinsic update carried forward |
| `light` / `heavy` | short | Multiply only the symbol covariance noise diagonal by 0.5 / 2 |
| `brief` | short | Fit a five-frame window with unchanged lookahead |
| `damp` | short | Scale feedback by 0.75 at the prior update |
| `split` | short | Exclude fit contributions across observed grid steps |
| `joint` | short | Apply split and damp together |
| `norm` | stock | Use normalized LMS after preamble training on the three short coded modes |
| `repeat` | stock | Repetition-aware MMSE for 150S/300S on both paths and 150L/300L on the station. Preserve 48 trellis steps after live combining |
| `slow` | stock | Halve both LMS adaptation steps after unchanged preamble training on the three short coded modes |

`study` events record the algorithm reached. The fit diagnostics count windows, included and excluded frame contributions, failed channel solves, failed symbol solves, and the number and summed residual variance of evaluated data symbols. They are aggregate diagnostics. A marker does not establish improved decoding.

## Local geometry check

From the repository root with GCC 14 and C++17, run

```sh
g++ -std=c++17 -O2 -Ithird_party/m110-modem/src experiments/m110a-study/geometry.cpp -o /tmp/m110a-geometry
/tmp/m110a-geometry
```

Expect ten checks from 150S through 2400L. The test uses direct index arithmetic to check forward and inverse mapping on full and zero-padded partial blocks, pair ordering, block length and live lookahead. The 75 bps Walsh path stays separate. This test does not qualify RF operation or establish conformance.

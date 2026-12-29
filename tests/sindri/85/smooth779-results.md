# 779 · A smooth localized fade still adds wrong clean deliveries

December 28 · Sindri · P0 I25 / I23 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/78010172d264f544a168248e73293dbdaf920e6b/SINDRI_BACKLOG.md)

**Keep buffered recovery off.** On two fresh 12800US payloads
with full sync, a smooth dip before noise gave 81 and 80 wrong bits
at the intended EOM. Each opt-in added two clean wrong deliveries
compared with off. A hard mute is unnecessary. Outside the busy
interval, stock delivered identical wrong bytes. Low constant
amplitude alone did not reproduce the failure.

| Inside, join 8185 | Off | Direct | Probes |
|---|---:|---:|---:|
| Intact or uniform, full sync | 0/4 | 4/4 exact | 4/4 exact |
| Intact or uniform, partial sync | 0/4 | 0/4 | 4/4 exact |
| Localized, full sync | 0/2 | 2/2 wrong | 2/2 wrong |
| Localized, partial sync | 0/2 | 0/2 | 0/2 |

Zero means no following report. No paired stock exact losses.
The partial-sync dips outside ended at the correct length with
90 and 84 wrong bits but failed clean at 20.40 and 23.14 dB.
Neither produced an inside report. The full-sync errors passed
at 30.96 and 33.05 dB. An exact partial-sync uniform control
passed at 28.33 dB, ruling out separation by simply raising the
minimum block SNR across these recoveries. All eight outside
controls per arm were clean exact. The four extra uniform cases
at 10585 started beyond the first end of 9288 and were exact in
all arms. Keep them separate from the matched inside comparison.

This is a local synthetic counterexample on two seeds with
correlated treatments. No estimate of field incidence or evidence
about streaming. No decoder edits, candidate or rerun of the 49.
Next test whether a sign reversal with unchanged sample power
also adds wrong payloads. Require unchanged first decisions,
all prior recoveries, no added wrongs and no stock losses.

## Reproduction

Use the research checkout with the landed [7277795 receiver](https://github.com/Alex-Pennington/mARScom-modem/tree/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110b-appc), Git, GCC 14.2 and Python 3.12 on Linux x86_64.

```sh
git fetch origin main
python3 -B tests/sindri/85/smooth779.py .
```

[Driver](smooth779.py) extends [778](fade778-results.md) with
fresh seeds 7790201 and 7790202. A 480-byte 12800US burst follows
a truncated 3200S burst. Use full sync or blank its first 64 symbols.
The localized gain is 0.625 + 0.375 cos(2πt/256) for 256 samples
starting at data symbol 184 of frame one. The minimum amplitude
is 0.25. Compare with unity and uniform 0.25. Add independent
noise after scaling, with nominal power 50 dB below the unscaled
follower for each sync condition. Each draw sums 12 centered
uniforms. Seed the separate generator at payload seed + 100000.
Reuse identical noise across gains and placements for each sync.

The discovery control at seed 7790101 showed that reducing level
can move the first report end ahead of the old follower position.
Use joins 8185 and 39385 for matched comparisons, and retain
10585 as a separate placement check for uniform attenuation.
Check timing on each waveform. First report JSON and bits must
agree across arms. Each delivered follower must reach its
intended 3840-bit boundary and match the corresponding outside
stock output byte for byte, even when wrong.

Columns are seed, blanked symbols, condition (0 unity, 1 uniform,
2 localized), join, first end, policy (0 off, 1 direct, 2 probes),
wrong bits (−1 absent), detection metric minimum block SNR and clean flag.
Require all 84 observations, the table and bit counts above and
minimum SNR within 0.02 dB. Unclean reports are excluded from
deliveries. The driver explicitly checks all three blocks for
erasures and the 25 dB threshold, including rejected EOMs.

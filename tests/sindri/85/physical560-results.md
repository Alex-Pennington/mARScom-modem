# Appendix C 560–562: physical continuation and selected-pass extent

**Decision (2026-12-26): preliminary, diagnostics only.** Reject the fixed
complex-gain forecast and reject replacement of the single-history forecast
by a two-shape forecast. Retain the latter as a *candidate research diagnostic*
for fading-channel abstentions. Neither proof of a physical continuation nor
of a new sync proves the additional decoded payload, and none of these tests
admits, repairs, vetoes or delivers a burst. Five wrong first-burst cases and
one withheld short-suffix case from 557 remain open. No production changes,
no breakthrough issue. Starting verified research checkpoint
`4107597a824f4aaf454df440a12d41d03e998af6`; see
[557 protocol and results](boundary557-results.md).

## 560: independent-of-payload endpoint geometry hypotheses

On copied 557 offline sources (stock policy only), trace the selected A/B
block/marker, A processed frame count, busy end and native probe-grid
coordinates. For 6400S first two blocks before the mode insertion, extrapolate
the last known 31-symbol pilot channel to the next three pilot locations,
287 symbols apart. Fit the 13 T/2-tap physical channel before the boundary,
check transfer from previous known pilot to last preceding pilot, then use
the unchanged complex gain. Score signed residual energy reduction
`1 - SSE / received_energy` on held observations with FIR guards. A secondary
magnitude coherence ablation ignores phase/gain and is not a valid fixed-gain
forecast. Require prior transfer and last fit >= 0.40 and >=2 of 3 held
forecasts >= 0.40. For a competing sync, use existing raw detector peaks
within +/-64 symbols of the physical boundary; search +/-6 T/2 samples using
only the first sync half to fit, then score the other half and fixed first/
last 32-symbol spans of the expected mode header (not a full independent
mode-code decision). All three held scores must be >=0.40. If both or
neither hypotheses pass, report conflict/unknown. No endpoint decisions use
transmit truth.

Targeted replay of six selected earlier-block cases (same 557 generators,
plus ordinary controls; 12 stock rows exactly match prior 557 on every
non-CPU result field):

| Seed | A frames / A blocks | B blocks | B marker (bits) | B chosen | 560 strict / coherence at early endpoint | 561 early outcome | Later B marker (bits) |
|---|---:|---:|---:|---|---|---|---:|
| 5561001 | 30 / 3 | 1 | 456 | yes | unknown / unknown | continue | 8816 |
| 5561102 | 30 / 3 | 1 | 1040 | yes | unknown / continue | continue | 7416 |
| 5561202 | 9 / 1 | 1 | 6864 | no | unknown / unknown | continue | absent |
| 5571002 | 9 / 1 | 1 | 1488 | yes | unknown / unknown | continue | 7400 |
| 5571201 | 9 / 1 | 1 | 768 | yes | unknown / continue | unknown | 8528 |
| 5571202 | 9 / 1 | 1 | 1552 | yes | unknown / continue | continue | 7872 |

All six true transmitted first bursts are two blocks at this earlier-block
test. The first two selected B one-block results while A had processed **30
frames / 3 blocks**, and A busy end was 13,736 and 13,790 9600-Hz samples past
the synthetic next-burst join (~1.43 s). The same-start bounded replay traces
18 A frames and two B blocks; five later B markers equal the true transmitted
payload length (not necessarily true bits/valid EOM). The sixth still lacks
a later EOM. B2 pilot-grid boundary 36–55 samples before the known synthetic
join, A replay busy end 40–59 samples before it. Raw held new-sync/header
support at B2 appears on all six (offsets 50, 66, 68, 82, 68, 62 samples
relative to predicted boundary; minimum of the three held reductions
approximately .69–.92), not at B1. This is evidence that physical extent and
processed-frame metadata differ. Do not simply use A's busy end or B's marker.

560 strict detects **0/6** residual continuations, coherence-only 3/6.
On 16 disjoint fresh waveforms (4 exact-prefix short/long twins per channel)
AWGN short 4/4 sync and long 4/4 continue; Poor long 0/4 strict continue,
2/4 coherence continue, two unknown even in coherence; short 1/4 sync,
3/4 lack target-mode lock/diagnostics. No false continuation observed.
Reject the strict forecast: stale timing/shape/gain is insufficient, and
coherence-only is not a safe gain prediction.

## 561: time-local phase/lag adaptation and held split

Fit each of the three preceding known pilot channels over native base +/-12
T/2 samples, before the boundary. Calibrate from the two earlier shapes on the
last preceding pilot. Select one history shape, lag +/-4 T/2 and complex
scalar on first 13 known pilot symbols ONLY; score last 13 with no refit.
Five middle symbols plus six T/2 guards per side separate the observations;
13 complex sample values per half. Predict each future pilot from the two
most recent prior full shapes using the same split. Require the previous
calibration train and held reductions and latest full fit >= .40, and at
least two of three future train and held reductions >= .40; competing sync
unchanged. Relative timing search is a channel-coordinate correction, not
a calibrated physical-path delay. One scalar can absorb pilot sign, so no
mode uniqueness proof. No payload truth or scored samples used for fitting.

Residual continuation 5/6 vs 0/6 strict at 560, and all six B2 replay sync
confirmed. Example 5561001 previous full-fit scores .11–.17 rise to .96–.98
after timing search, with selected coordinates displaced -6/-7/-8 T/2.
5571201 remains unknown: future train .901/.602/.414, held .846/.221/-.095
despite good pre-boundary fits. 5571202 passes two of three held tests
(.440/.266/.699). Compare 560 and 561 on the identical 12 residual stock
rows: zero non-CPU field changes.

Fresh 561: ten disjoint paired waveforms of each true extent, five per
channel: same/mixed rates, boundary, truncated modulated decoy and null
noise tail (remove synthetic signal before appending the noise tail). At
the first physical boundary, using only original (non-replay) target-mode
lock rows; missing separated, not counted as unknown or correct.

| Channel / true extent | 560 fixed: continue / sync / unknown / missing | 561 split: continue / sync / unknown / missing |
|---|---|---|
| AWGN long (5) | 5 / 0 / 0 / 0 | 5 / 0 / 0 / 0 |
| Poor long (5) | 1 / 0 / 4 / 0 | 4 / 0 / 1 / 0 |
| AWGN short (5) | 0 / 4 / 1 / 0 | 0 / 4 / 1 / 0 |
| Poor short (5) | 0 / 3 / 1 / 1 | 0 / 3 / 1 / 1 |

Matched continuation diagnostic gains 3, losses zero, no false continuation
on ten short controls (one missing target-mode lock); two noise tails
appropriately abstain. A modulated decoy's verified sync is a physical
boundary, not a verified second payload or completed burst. The remaining
long miss is 5611201. The six residual pairs are reused diagnostics; these
20 new waveforms are separate held-out tests. Neither is a delivery gate.

## 562: two-history channel shape subspace

Falsifiable alternative: the one-scalar history may not predict relative
gain evolution of two paths. Use two prior shapes rather than one; align
their known-symbol predictions to a common observation grid, require base
difference <=4 T/2 and common support >=9 complex samples per split (max
13). Select common lag +/-4 and two complex scalars **on train only**, with
normalized columns, fixed 0.02 ridge and require 1 - squared column coherence
>=0.01 (abstain when nearly collinear). Freeze both coefficients and evaluate
held last 13-symbol half. Same prior calibration, threshold .40 and two-of-
three support. This is a two-shape subspace, not evidence of exactly two
physical paths; the shape can be affected by timing and estimation noise.

Test only the two unresolved, observed 561 continuation misses and their
ordinary controls: 5571201 held reductions .897/.518/.330, and 5611201
.825/.764/.790, both now physically classify as continue. 5571201 replay
still verifies competing sync at B2. Short target-mode miss 5611201 remains
missing. All four stock rows non-CPU exact versus 561. Test fresh disjoint
562 twins (12 waveforms = 3 short/long pairs per channel; mixed, same-rate,
and null tail) with both scorers on the same original-lock rows.

| Channel / extent | 561 split: continue / sync / unknown / missing | 562 subspace: continue / sync / unknown / missing |
|---|---|---|
| AWGN long (3) | 3 / 0 / 0 / 0 | 0 / 0 / 3 / 0 |
| Poor long (3) | 3 / 0 / 0 / 0 | 3 / 0 / 0 / 0 |
| AWGN short (3) | 0 / 2 / 1 / 0 | 0 / 2 / 1 / 0 |
| Poor short (3) | 0 / 2 / 1 / 0 | 0 / 2 / 1 / 0 |

Rank-2 standalone adds zero new fresh continuation detections and loses 3/6
(three AWGN collinear refusals, expected from conditioning). No false
continuation observed. **Reject rank-2 replacement.** A sequential
single-shape-first fallback on abstentions is an unvalidated research
hypothesis, not a promoted detector: evaluate on newly disjoint twins and
held data words, require no conflicting new sync, no extra false continuation
and no matched losses. The two residual rescues do not constitute a fresh
gain. Do not tune to these two cases or interpret pilot presence as payload.

## Reproduction

Linux x86_64, GCC 14.2.0, Python 3.12.16, C++17 -O3. Native public source and
public deterministic generators from the 555–557 kits; modifications only to
copied source/build directory. No private input, raw output or live/radio
operation. From research branch with these scripts and existing dependencies,
from repo root (use fresh absent output directories):

```sh
for n in physical560 pilot561 subspace562; do
  d="/tmp/sindri-$n"
  python3 -B "tests/sindri/85/$n.py" --root . --out "$d" --phase residual
  python3 -B "tests/sindri/85/$n.py" --root . --out "$d" --phase fresh
  python3 -B "tests/sindri/85/$n.py" --root . --out "$d" --phase summarize > "$d/summary.jsonl"
done
```

Generator seeds are explicit in each script. 560 16 fresh, 561 20 fresh,
562 12 fresh, distinct deterministic waveforms; paired within each seed
with exact-prefix shorter/longer codewords. For first endpoint aggregate
only extent replay flag 0 and block 1, count once per case/seed; for later
boundary check extent replay flag 1 and block 2. Missing expected case keys
are missing diagnostics, not decoder misses. Residual compare only the
selected earlier-block row for each designated seed; ordinary controls
are not independent repeats. Compare receiver result JSON excluding CPU
timing; stderr traces are diagnostic, repeated physical observations within
one original candidate are deduplicated. 562 used a byte-identical existing
561 copied source tree, patched and rebuilt; the documented clean build
chain was not rerun from a fresh public clone. Diagnostic rates are small,
dependent and not deployment estimates.

## Next action / acceptance blockers

P0 remains wrong first deliveries (five B-only) and one withheld correct
payload. Next after the bounded 560–562 investigation, return to disjoint
WID 0 earlier-word calibration per 558–559 (anti-starvation). Then separately
test physical split-pilot fallback plus a *payload* test: compare
re-encoded additional block hypotheses against held A/B-independent raw
data observations using channels calibrated only on known earlier pilots,
account for shape uncertainty/timing, perform paired true terminal/longer
prefix, same/mixed/decoy/noise and independent transmit controls. Investigate
selected B vs A extent and busy interval separately; do not relax the 557
raw disagreement guard. Require zero wrong deliveries, preserve all 49
current probe-assisted primary recovery identities (stock/direct 21/25),
zero paired exact/raw losses, extra clean or altered following identities,
and full frozen integrity/regression/interoperability, live timing,
independent transmitter, native ARM64, CPU/RSS checks. None of these larger
acceptance tests was run in this diagnostic; no delivery recommendation.

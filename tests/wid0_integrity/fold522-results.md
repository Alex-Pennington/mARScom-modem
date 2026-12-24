# WID 0 SHORT · separating gain errors from errors in waveform scoring

December 23, 2026. **Keep factor 2. Reject guarded interval scoring, clipping and percentile ranking for advancement.** All three lost a known 17-bit repair on block 8 of 5193006. No production settings changed. These synthetic tests measure candidate selection within a block. They cannot establish a change in EOM delivery rate.

## Does clean evaluation rescue a path that is already present?

On 5203004 block 5 the natural list missed the correct word. [The previous test](pairs521-results.md) forced two or three true Walsh dibits and regenerated both lists. Stronger rivals entered with the reference. [This test](fold522.py) freezes each of those four lists, the original lock, the three smooth gain modes and the full noisy list's ridge penalty at each timing. Only the observations for fitting and evaluation change. The two other blocks use unmodified candidate lists. The appended simulation reference is excluded from all searches.

N means noisy and C means clean. The first letter is the gain fit and the second is evaluation. Each row includes the midpoint and previous-block timing predictions, each with two fold alignments. Scores sum negative held-out squared residuals after removing the common energy term and dividing by full noisy energy. Fit outside the test intervals with a one-interval guard on each side. Evaluate every interval once per alignment, in groups of 10/10/10/10 or 5/10/10/10/5 without wrapping. The splits hold out gain samples only. All observations had already influenced list generation and tracking.

| Noise, block and forced intervals | Words | Full noisy rank, mid / previous | NN ranks, mid then previous, origins 0 and 5 | NC wins | CN wins | CC wins |
|---|---:|---|---|---:|---:|---:|
| 5203004 b5, 27 38 | 3,060 | 63 / 63 | 58 78 / 55 76 | 4 | 0 | 4 |
| 5203004 b5, 29 38 | 3,064 | 78 / 70 | 27 134 / 21 122 | 4 | 1 | 4 |
| 5203004 b5, 15 28 38 | 3,053 | 38 / 38 | 17 75 / 22 72 | 4 | 0 | 4 |
| 5203004 b5, 23 28 38 | 3,055 | 46 / 44 | 34 138 / 43 121 | 4 | 0 | 4 |
| 5153008 b7 at +2.9 dB | 3,034 | 2 / 2 | 3 2 / 3 2 | 4 | 4 | 4 |
| 5193006 b8 at +3 dB | 3,059 | 1 / 1 | 2 2 / 2 3 | 4 | 4 | 4 |

On 5203004 the correct word led in **0/16 NN, 16/16 NC, 1/16 CN and 16/16 CC** comparisons. The margin over the strongest other word, selected separately in each arm and multiplied by 10,000, ranged from −125.55 to −48.75, +34.20 to +77.34, −30.17 to +3.79 and +56.51 to +95.46 respectively. These are dependent views of one observation. Clean gains alone usually left a stronger rival.

Checked both streams against the separate tracked trace on the same 2,496 sample positions with stride two. The full noisy score matched the original scorer across all candidates within 1e−10. Direct time-domain augmented least squares agreed within 1e−11 per interval on the reference, full noisy winner and strongest rivals from every arm.

## Which observations reversed the ranking?

[Interval sensitivity](localize522.py) fixes the noisy fits and seeks the fewest shared evaluation changes that leave a margin of at least 1e−9 against every other word at both timings and both alignments. A binary program over 40 intervals adds violated rival constraints until the optimum passes a full check. Excluding each chosen interval in turn tests whether every minimum solution needs it. HiGHS used one thread and zero relative gap.

- In table order, the four forced lists needed 4, 4, 4 and 6 clean replacements or 7, 6, 7 and 12 erasures.
- Across all 16 comparisons together, six clean replacements sufficed at zero-based intervals **8, 15, 17, 27, 33, 36**. The smallest margin was 0.00003528. Every minimum set required 15, 17, 27 and 33. Erasure required all 13 of 0, 1, 2, 5, 7, 15, 16, 17, 18, 27, 28, 29 and 33, with minimum margin 0.000055621.
- Interval 38 mattered for admission in the previous test. Here every list already constrained it. Evaluation could recover the lead without replacing 38. No inference follows for an unconstrained search.
- On 5153008 a single clean replacement at 28 sufficed, versus four erasures. On 5193006 one clean replacement such as 6 sufficed, versus erasing 14 and 15. All placements use simulation truth.

[Noise decomposition](terms522.py) expresses the score for training and evaluation noise scales a and b as `C + aT + bE + a²Q + abI`. It reconstructs all nine combinations of −1, 0 and 1 within 1e−12 and separately checks Q + I by fitting noise alone. For 27 and 38 at midpoint, origin 0, the correct word minus the 27-error NN winner gave +352.334 clean, −224.464 training, −204.849 evaluation, +130.322 quadratic training and −120.904 interaction in the same scaled units. The resulting margin was −67.56.

Across the 16 comparisons, the linear evaluation term favored the wrong NN winner every time. Removing only that term restored first place 16 times, removing only linear training restored it zero times and deleting both quadratic terms worsened all 16 ranks. The worst linear evaluation contribution occurred at 6 nine times, 15 six times and 8 once. These counterfactuals require access to the clean waveform.

## Do the effects survive different noise?

[Redraw](redraw522.py) was frozen at bf325e29ba596b5403bfffdc4509ea87a51cfaf7 before evaluation. Generate six filtered stream-1 noise draws per lock, retaining the original clean waveform, positions, frequency correction, amplitude scale and lists. Regenerating the original noise matched the observed residual to less than 6.2e−12 maximum complex error. Clean and original projections matched the prior calculation within 1e−10. The last column uses the same new draw for fitting and evaluation on disjoint intervals.

| Original noise | New inclusive range | Original fit, new evaluation | New fit, original evaluation | New fit, new evaluation |
|---|---|---:|---:|---:|
| 5203004 | 5220001–5220006 | 67/96 | 4/96 | 51/96 |
| 5153008 | 5220011–5220016 | 17/24 | 16/24 | 10/24 |
| 5193006 | 5220021–5220026 | 24/24 | 14/24 | 15/24 |

Counts are correct-word wins. On 5203004 the six draws contributed 3/16/16/1/16/15, 0/0/2/0/2/0 and 8/12/16/1/10/4 wins respectively, each out of 16 per draw. With fresh noise in both roles, origin 0 gave 16/48 and origin 5 gave 35/48. The asymmetry on 5203004 is strong but varies by burst and boundary. There are only six fresh draws per fixed lock. This experiment never reacquired, regenerated lists or delivered a payload.

## Can one observation support a safer rule?

[Bounded interval evidence](limit522.py) averaged the two alignments per timing. Compare plain sums with clipping around the per-interval candidate median at 1.345 times the pooled median absolute deviation divided by 0.67448975, and with summed within-interval percentile ranks.

| Natural list | Plain ranks | Clipped ranks | Percentile ranks |
|---|---|---|---|
| 5153008 b7 at +2.9 dB | 2 / 2 | 12 / 12 | 7 / 8 |
| 5193006 b8 at +3 dB | 2 / 2 | 2 / 2 | 13 / 18 |

All three selected a 20-error word on 5193006 at both timings. None cleared the required repair and regression checks. No receiver rule earned a new validation panel.

## Does the source of the candidate list matter?

[Matched list swaps](donor522.py) use earlier synthetic observations with identical payload, fade, SNR and block within each group. Each observation keeps its own tracking, waveform and full-score penalty. The original scores were reproduced within 1e−10. Compare the list from that observation, the union of lists from other noise draws, and the union of all lists. Each list already contained the reference. Both timings gave identical ranks.

| Payload / fade, SNR, block | Noise | Own rank | Other draws only | All lists | Own winner errors |
|---|---:|---:|---:|---:|---:|
| 5152585 / 5151157, +3 dB, b7 | 5153008 | 2 | 2 | 2 | 20 |
| same | 5156006 | 2 | 1 | 2 | 11 |
| same | 5203007 | 1 | 1 | 1 | 0 |
| same | 5203008 | 1 | 1 | 1 | 0 |
| 5182388 / 5181429, +2 dB, b8 | 5183005 | 10 | 1 | 10 | 23 |
| same | 5196006 | 5 | 1 | 5 | 16 |

The first group here uses +3 dB throughout, distinct from the +2.9 dB regression above. The two block-8 lists shared just one word, the correct one. Three of four failures disappeared with other draws alone. Keeping the original competitors preserved all four failures. On 5153008 the same 20-error outcome survived with the 5156006 list.

A size check conditions on retaining truth and uniformly samples as many rivals as in the smallest list in each group. Given n rivals of which k beat truth, the probability of dropping all k when retaining m is choose(n−k,m) / choose(n,m). For 5156006 and 5183005 the original lists were already the smallest, so this probability is zero. For 5196006 it is 1 / choose(3071,4), about 2.70e−13. These are thinning probabilities, not significance tests. Candidate identity matters. The selected cases cannot show how often a different list would omit truth or isolate the effect of tracking.

## Reproduction

Start from [521](pairs521-results.md) at b8908f03afb090e9878a8f1e3eb29e0311c9f9bc with its private trace515, native516 and clean519 setup. Scripts verified through eb8f2701f180c9b47227e60304b602b321f02d08. Use the three target tuples in pairs521.py and the six saved observations in donor522.py. WID 0 SHORT, 360 bits, EOM 360, three preamble frames, 9600 Hz, −75 Hz, −20 ppm, one Gaussian path at 0.5 Hz two-sigma Doppler, eighth-order 300–2700 Hz filter, SNR referenced to 3000 Hz before filtering. Primary payload / fade / noise 5202481 / 5201303 / 5203004 at +4 dB. The block-8 repair uses 5192291 / 5191425 / 5193006 at +3 dB.

Linux x86_64, GCC 14.2, C++17 -O2, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Set PYTHONPATH to the absolute tests/wid0_integrity directory. Run from private scratch with the existing fixtures. fold522 creates a new private cache and refuses to overwrite it. Reuse an intact 12-file cache by skipping that first command. redraw522 builds the noise518 helper if absent. Recorded process CPU and peak RSS were 22.64 s and 198,416 KiB for fold522, 5.89 s and 182,060 KiB for redraw522, excluding child CPU. These are local diagnostics only.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in fold522 localize522 redraw522 terms522 limit522 donor522
do
    python3 "$PYTHONPATH/$name.py"
done
```

Script SHA-256 values

```text
df96ec947c4b13bb6c3a610397e0e7d10c2276eec376a9198f640876788a07fd  donor522.py
2de30085548dbfb9ee0533d40b2b70b3dc9ae78c32aec928ce23344b3ffa3adc  fold522.py
abb873d9a0dc58b66fe77f768d5d461a141020836327a8e8842323b8cef9566f  limit522.py
463a00c3892bd9d33afe2009d852abe66417c1c5e06d00a955a89c534d917a74  localize522.py
c4dea897d81ecb4299ea103503cbd18a2cb5ae3e70fae092e887d1d019ca5548  redraw522.py
448531182906c3dee7fa05683173147c103c0b8f62e29c721bd03d5bc92b316c  terms522.py
```

## Handoff

Test whether generating candidates from the same noise used to rank them favors wrong words. In a private native516 overlay replay 5203004 block 5 and the six 5220001–5220006 draws on its fixed lock. Use noise518 and the clean519 capture pattern. Log the timing, compensation and finger masks actually used at both passes. Require the original samples, soft scores and candidate lists to reproduce before comparing draws. Rebuild natural first and refined lists separately for each observation, then repeat with the four force521 constraints for diagnosis. Hold the scoring observation, both neighbor timings and its own penalty fixed. Compare each own list with each other draw’s list and their union. Count absent truth separately from lower-ranked truth, track wrong winners and control list size. Treat these draws as development data. A second observation and true labels are diagnostic only. Screen any single-observation rule on known repairs and exact controls before freezing it for disjoint paired tests. Require an exact gain and reject any exact loss, newly wrong delivery, worsened block or null acceptance. Reserve large panels for Sindri.

The [controller](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-7948546509) reported both requests registered and queued and [later reported x86 starting](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/64#issuecomment-7999086633). No verified private task exports were available for this review. On receipt, prioritize [the frozen endpoint protocol](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md) and pool_gate.py. Verify 709 tasks and digests per target and 144 shared comparisons. Report exact gains and losses, newly wrong deliveries, noise controls, CPU, elapsed time and RSS for the study. Keep smoke, bridge and x86 pilot outside the 20,720 primary pairs. No new pool request.

# 603 — native recovery overwrites exactly refined WID 0 words under known physical timing ramps

**Decision (2026-12-26): independently reproduce the 602 mechanism on a disjoint public synthetic seed. Keep native integrity and recovery rules unchanged.** Two previously observed 6020104 weak timing twins plus the new 6030102 positive timing ramp return the correct 240-bit EOM length with 19, 22 and 23 wrong bits respectively. On all three, the native second-pass word was exact before `walsh_recover`; the final stage overwrote it. This is a material preliminary integrity observation about the existing receiver on deliberately perturbed waveforms, not a new candidate-induced regression, real-world rate, or verified fix.

## Native trace and control design

On 6020104 base and both timing ramps, plus disjoint 6030101 (−6 dB) and 6030102 (−12 dB) seeds, base, both ramps, one phase-only control and null per seed. Same deterministic generator [602](marginal602-results.md), no old panel. Add read-only records only for blocks actually eligible for native final recovery; reproduction uses same physical geometry, no truth in RX or candidate ranking. Log native eligibility, measured delay, frozen entry timing, score and selection provenance for original refined and chosen words. Full native scorer fits two complex gains in 20 ms intervals and searches the three integer sample alignments around entry timing; the winner can be either a retained trellis candidate or a one/two-bit local neighbor of a shortlisted candidate. Recompute both native scores exactly. For diagnosis only, reuse each already-chosen word at every native alignment, fit two complex gains from the first half of each interval and measure normalized explained energy (1 - SSE / E) in its second half without refitting; use maximum training score to choose alignment separately per word. No output effect or new search; candidates were selected using the full record, so this is not independent acceptance evidence. Negative held score means worse than predicting zero.

All 13/13 output strings and inherited trace lines identical with diagnostic off/on. Enriched three rows replicate 602 exact status and stage counts. Fresh 10 rows: seven exact (both baselines exact, three of four timing ramps exact, both phase controls exact); one newly observed wrong complete EOM under positive weak ramp, two null no EOM; no newly wrong from instrumentation. One pair of seed twins shares payload and noise, so only two distinct seed clusters establish this mechanism. Both adjacent words exact at all three stages for each wrong delivery; each has only word 1 corrupted, all 240 bits recovered at correct endpoint.

## Eligible native recovery

| Case | Mean correlation | Delay (samples) | Entry tau (samples) | Native stage wrong bits | Native refined score → chosen score | Chosen initial list rank |
|---|---:|---:|---:|---|---|---:|
| 6020104 + ramp | .269033 | 10 | −.440790 | 23 → 0 → 19 | .08990206 → .09662583 | absent (local neighbor) |
| 6020104 − ramp | .288408 | 10 | −.440790 | 20 → 0 → 22 | .10003040 → .10020628 | 0 |
| 6030102 + ramp | .281546 | 10 | +.292451 | 20 → 0 → 23 | .09728767 → .10134361 | absent (local neighbor) |

All three pass existing recovery eligibility (nonweak, q < .32, alt wins = 1, width 40, delay nonzero); native delay exactly equals rendered relative path delay of 10 samples. Each path list has 1,537 entries including original; the final native winner genuinely has higher native full score (not tie). The two plus winners arise during local search, not from the ranked trellis entries. The model uses a single timing grid per word despite gradual imposed envelope motion. Evidence identifies where objective preference departs from correctness; does not prove which modeling limitation drives the errors.

Three repeated B0 recovery invocations in 6020104 (one unique pre-disturbance word; exact original and unchanged native winner, same q .308654, delay 10, zero tau, full .14526536). No eligible recovery changes in the seven other fresh exact rows; coverage lacks a genuine beneficial overwrite control and cannot validate a veto.

| Case | Training aligned original → chosen | Chronological held original → chosen | Held favors wrong winner? |
|---|---|---|---|
| 6020104 + | .131094 → .127681 | −.030664 → −.004696 | yes |
| 6020104 − | .138549 → .134727 | −.002006 → −.003287 | no |
| 6030102 + | .151527 → .144288 | −.037068 → −.025716 | yes |
| 6020104 B0 (unchanged) | .172932 → .172932 | .035866 → .035866 | n/a |

Training selects +1/−1/+1 respectively for both candidates. Chronological held preference still favors wrong overwrite on both plus-ramp cases, including disjoint seed, at the same alignment. All six held scores for the three wrong target words are negative. This is poor model support, not sufficient for a general abstention or recovery veto; already-accepted useful recovery on other channels may have negative scores. Reject relative held improvement as a discriminator on these controls. Do not tune a new cutoff on these three cases or replace native search. Need independent prospective calibration including changed-to-exact beneficial overwrites, controls spanning timing, path fading, phase, null, CPU/RSS and full exact-delivery integrity. Any new recovery model must be independently tested before selection; the frozen pool gate still requires no newly wrong or lost exact. C85 mode provenance remains next bounded task; W0 I02/R04 retains higher-priority unresolved mechanism.

## Reproduce

Linux x86_64 with g++ 14.2.0 C++17 -O2 -ffp-contract=off, Python 3.12.16 NumPy 2.3.5 SciPy 1.17.0. Freshly compiled from prepared 599 source trace. Public research branch root:
```sh
python tests/wid0_integrity/recovery603.py --root . --out /tmp/recovery603
```
Optional --prepared /tmp/marginal602 to copy already built trace source. Aggregate rows in summary.jsonl. All candidate word identifiers discarded from summary, no raw waveforms, traces, private evidence, caches or binaries committed. No full fresh-clone verification, production change or breakthrough issue.

# Direct-only WID 0 SHORT recovery · 23 December 2026

**Keep stock factor 2. Reject the two-symbol gain radius. Hold the four-symbol alternative out of production.** No fresh exact gain. One selected correction, one fresh payload regression at an unchanged valid endpoint. This local experiment is separate from the queued native pool study.

## Candidate availability versus ranking

[one478.py](one478.py) leaves stock eligibility (nonweak, quality below 0.32, alternate boundary wins) intact. When no delay is measured, it visits 1,536 paths from the refined soft bits plus the unchanged word. For each candidate and each held-out Walsh symbol it fits a single complex coefficient to nearby samples by least squares. The target and guard are excluded. The score is one minus summed held-out squared residual divided by received energy, at central timing. It uses the candidate with strict improvement over unchanged. Candidate generation still uses the burst observations. This is internal cross-validation, not independent test data. The transmitted fixture is consulted only after selection for the audit.

On 4760002, single fading at −3 dB, block 4, unchanged had four errors. Ordinary single-template fit chose a 19-error word. The two-symbol radius chose 21 errors. Its score was 0.066677 versus 0.064122 for truth and 0.050309 unchanged. Three list entries scored higher than truth. Twelve disjoint single-path controls (4780001–4780012) had no zero-delay search, hence no active safety evidence.

For the −3 dB two-path block 1 the original list missed by at least 11 bits. The stock 16-error winner scored 0.116005 versus 0.113181 for a diagnostic reference scored outside the search. Adding the correct word as a final competitor alone cannot recover it. Two-template held-out scoring preferred truth (0.057306) over the winner (0.004866) and the refined word (0.026382). No claim about its full held-out rank. The higher-count and wide fields in one478 apply only to zero delay.

## Wider fit and disjoint controls

[four479.py](four479.py) froze the four-symbol radius at dde29bdb76b5cb3a95474cd6dbf7787e7866d13a after the exploratory win on 4760002. It restored the entire 240-bit payload in reversed arm order. A forced diagnostic on the same seed's +8 dB two-path control left seven clean words unchanged. Exclude both development cases.

The fresh screen selected the first eight seeds from 4790001 onward with payloads of at least 40 bytes, without channel or outcome selection. Each group shares a payload seed across five scenarios. Each stock/experimental pair uses identical audio. These 40 cases are dependent within groups. The two arms agreed on all delivery classes.

| Scenario | Exact | Wrong | Missing |
|---|---:|---:|---:|
| Single −3 dB | 2 | 2 | 4 |
| Single −1 dB | 3 | 1 | 4 |
| Dual −3 dB | 3 | 1 | 4 |
| Dual +8 dB | 8 | 0 | 0 |
| Filtered noise | 0 | 0 | 8 |

Zero exact gains or losses, zero new wrongs and zero noise accepts. Fifteen eligible in-range words in eight cases, all nine clean words preserved. One missing message (4790015) also changed bytes and remains missing. Total instrumented thread CPU was 59.765 s stock and 65.847 s experimental (+10.2%). No timing or memory qualification. The code still computes unnecessary ordinary scores and builds redundant templates.

## Same endpoint, opposing effects

[why479.py](why479.py) confirmed the three changed deliveries on 4790011 in reverse order at EOM 360. Only block 6 changed. No measured delay also occurred with two simulated paths.

| Scenario | Errors before → after | Fixed / introduced | Nearest distance | Entries scoring above truth |
|---|---:|---:|---:|---:|
| Single −3 dB | 28 → 23 | 14 / 9 | 7 | 997 |
| Single −1 dB | 16 → 23 | 6 / 13 | 5 | 216 |
| Dual −3 dB | 22 → 22 | 4 / 4 | 8 | 1279 |

The single-path winner was bit-identical at both SNRs. The correct word was absent and its diagnostic score below unchanged in all three cases. Gains in score on the two single-path cases (0.008716 and 0.009462) both exceeded the development repair (0.008191). A minimum margin retaining that repair also retains the harmful change. Across the three changed deliveries 24 bits were fixed and 26 introduced. Stock endpoint agreement alone cannot stop the damage.

## Crossed diagnostics after the screen

[cross479.py](cross479.py) held the 45-byte payload, −1 dB SNR, single path and offsets fixed. Two fading streams were each crossed with four noise draws. The channel scales noise by signal power, so matching noise means matching the standard-normal draws. With fade 4790011 the original noise reproduced 16 → 23 errors. Three other noise draws yielded missing EOM in both arms with insufficient returned bits for block 6. This censors the comparison. It cannot establish invariance of the wrong word to noise. With fade 4791001 three wrong messages became exact and one remained exact. Block 6 was scored on all four.

[payload479.py](payload479.py) then changed only payload seed at fixed length for each of these two fade settings, using noise 4790011. Each cell shows stock → experimental errors in block 6 where delivered. All deliveries ended at bit 360.

| Payload seed | Fade 4790011 | Fade 4791001 |
|---|---|---|
| 4793027 | 25 → 19 | Missing both |
| 4793058 | Missing both | 22 → 0 exact |
| 4793164 | 20 → 12 | 24 → 14 |
| 4793197 | 15 → 27 | 26 → 23 |

The favorable fade supported an exact repair on a different payload but also incomplete repairs and an absence. On 4793197 under the original fade, the override added 12 net errors. These are selected channel diagnostics. Keep them separate from the 40 fresh pairs. No statistical or interoperability claim.

**Next falsification.** On these six delivered block-6 comparisons, log nearest refined and first-pass list distances, score truth only after selection, and compare the same fixed four-symbol residual on the union. Determine whether the four partial improvements and one deterioration are limited by candidate availability or ranking. Test whether the union loses the exact repair or damages a clean word. Include 4760002 single as a positive and its +8 dB shadow as a clean control. Do not tune on these cases or repeat an unselected panel. Prioritize verified Sindri exports on arrival.

## Reproduce

Baseline 4520b57b53c1b84234a34185cc5e0edc2aded8a8 with scripts through 01ac9552944b146683f426d8965c53014f56f7cb. Linux x86_64, Python 3.12.16 assertions enabled, GCC 14.2.0 C++17 -O2. Synthetic WID 0 SHORT, 9600 samples/s, 300–2700 Hz, 0.5 Hz Gaussian Doppler, SNR referenced to 3000 Hz, signed 75 Hz and 20 ppm, matched audio and balanced fresh order. The scripts specify seeds, tap spacing, relative power and order. In an empty private build directory with SRC set to the absolute checkout root run

```sh
export PYTHONPATH="$SRC/tests/wid0_integrity"
python3 -c 'import generate,predictive_panel,sys; generate.build(generate.P(sys.argv[1])); predictive_panel.build()' "$SRC"
python3 "$PYTHONPATH/one478.py"
python3 "$PYTHONPATH/four479.py"
python3 "$PYTHONPATH/why479.py"
python3 "$PYTHONPATH/cross479.py"
python3 "$PYTHONPATH/payload479.py"
```

Keep logs private. Exclude the first four one478 rows and first two four479 rows from fresh counts. E/W/M signify exact, wrong and missing. First two labels are stock and experimental, optional third is the offline endpoint lock. Four479 check fields give zero-based block, list size, original errors, chosen errors and score change. CPU in thread ns. Crossed runs use the instrumented four479 build and private scratch copies. No worker, production or waveform changes.

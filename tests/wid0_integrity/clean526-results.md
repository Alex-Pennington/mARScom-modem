# WID 0 SHORT · separate noise in gain fitting from noise in ranking

December 24, 2026. **Keep stock factor 2.** Correct words won every noiseless comparison at the original locks. The largest ranking failures appeared when noisy gain estimates and noisy evaluation were combined. A smooth per-word fit repaired both target deliveries. It also worsened a new payload. These are offline synthetic diagnostics.

## Fixed receiver timing and candidate sets

[clean526.py](clean526.py) copied the simulator signal before noise addition and separately regenerated noise from the original seed, stream 1 and measured noise variance. Each component passed independently through the same bandpass, downconversion, receive filtering, interpolation and frequency correction. The full noisy observation fixed timing, frequency, candidate generation and every original decoder choice. All six expanded traces reproduced byte for byte. Maximum absolute error in reconstructing all three sample grids was 1.35e−14. The projected scores matched [project525.py](project525.py) on every word to 1e−10. Explicit residual calculations independently checked the true word and the winning rival. References never entered receiver selection.

Each row uses one fixed union of distinct words. C means clean, N original noisy. The first letter supplies the five-interval label-independent gain projection and the second supplies the scored observation. Rank 1 is best. Last column gives the true score minus the **same NN winner's** score in CC, CN, NC, NN order, multiplied by 1,000 and divided by original noisy energy. Other rivals can win in other columns.

| Payload / block | Words | CC | CN | NC | NN | NN bit errors | Margins |
|---|---:|---:|---:|---:|---:|---:|---|
| 5250108 / 1 | 3042 | 1 | 2 | 1 | 22 | 20 | 18.721, 5.088, 19.716, −5.123 |
| 5240504 / 1 | 3029 | 1 | 1 | 1 | 3 | 13 | 13.479, 2.377, 14.283, −5.606 |
| 5240502 / 1 | 2941 | 1 | 1 | 1 | 2 | 27 | 11.440, 9.930, 14.056, −3.115 |
| 5250109 / 1 | 2986 | 1 | 1 | 1 | 3 | 22 | 14.029, 7.270, 12.108, −2.023 |
| 4700985 / 6 | 3033 | 1 | 1 | 1 | 3 | 12 | 30.427, 4.432, 31.921, −2.574 |
| 4710365 / 0 | 3057 | 1 | 36 | 1 | 177 | 27 | 10.392, −1.150, 13.199, −9.030 |

For 5250108 evaluation noise alone let a different rival win. Against the eventual NN winner the interaction NN − NC − CN + CC was −11.206 in the table's units. For 5240504 it was −8.787. Neither case requires a noiseless ranking defect. This does not exclude filter mismatch reducing the margin. The noiseless test gave no reason to replace the passband model in this trial.

Four new noise draws per lock, 5260001–5260024 in table order, ranked truth below first in 3/24 clean-training tests, 2/24 clean-evaluation tests and 11/24 same-noise tests. Training on draw 1 and testing on 2, then training on 3 and testing on 4, gave 4/12 losses. On 5240504 even disjoint draws yielded a 25-error winner once. Shared noise is not necessary. These comparisons reuse a list, observation lock and channel selected using the original noise. They do not measure independent delivery rates.

## Model test and full receiver challenge

[trend526.py](trend526.py) limited gain variation over 40 Walsh intervals to three complex polynomial coefficients. Smoothing the common gain still gave 26 errors on 5250108. A separate least-squares fit per candidate using all center samples put truth first on five of six original noisy blocks and 19/24 new noise draws. It replaced a correct word with 23 errors on dual-path 4710365. The direct fit uses the same samples for estimation and ranking. A separate NumPy least-squares solve checked each best score.

[route526.py](route526.py), frozen at 391bd427bff24825214c6947b2ee1d8e1037b22f before fresh validation, keeps the native entry trigger. Use the expanded predictive path if the four preamble folds support the native delay or the [short-spacing check](transfer524.py) passes. Otherwise fit the direct quadratic to each distinct union word at center timing. The C++ moment solver was checked against the Python scores and selected words on available direct traces. Revert the entire output to stock if EOM presence or position differs. Replay identical hashed audio for each pair.

| Selected comparison | Stock → routed payload errors |
|---|---|
| 5250108, 5240504, 5240502, 5250109 | 13→0, 19→0, 16→0, 0→0 |
| 4806902 with real-first draws | 0→0 with +0.5 sample preamble adjustment |
| Five regressions in order 4700182, 4700202, 4700784, 4700985, 4701030 | 4→0, 19→0, 18→0, 22→0, 21→12 |
| 4710175, 4710365, 4710420, 4710436 | 22→0, 18→0, 18→0, 22→0 |
| 4700083, 4700096 | Both raw repairs exact. Both remain missing after endpoint confirmation |
| 4701004, 4710427 | Both missing in stock and routed outputs |
| 5250110, 5250111 | 12→0, 21→21 |

New payloads 5260101–106 on the three archived channels gave 19→22, 24→0, 0→0, 21→0, 19→0 and 21→0 errors. Only 5260102 added an exact delivery over the spacing veto. **Reject the unrestricted route** for worsening 5260101 at the same EOM. Six independent bursts 5260201–206 gave two single misses, one dual miss, one exact dual and two silent nulls in both arms. Only the missed dual entered recovery. No independent exact gain.

## Why 5260101 failed

On 5260101 block 1 the first pass lost the correct path, with true-state rank 7486. The refined list retained it at rank 1 within its own state. It was 75th by expanded waveform score and third by direct quadratic score. The latter chose a 22-error rival. [Deleting one interval at a time](omit526.py) changed the winner on 10/40 omissions. Requiring unanimity suppresses the regression but also loses 5260102 and 5260104, each with one flip. Corrected 5250108 had 15 flips. A simple count cannot order these cases by safety.

[One refined survivor per state](state526.py) recovered 5260101, but excluded truth on 4701030 and produced 23 errors against stock's 21. Maximizing normalized fit over the three timing positions kept that error. Instead [agree526.py](agree526.py) retains the entire stock output if any direct quadratic winner ties or is absent from the 64 state leaders. This is a subset membership test since the full-list maximum also maximizes any subset containing it. The preamble and marker guards remain in force. Freeze c267d493f7f4f977b257b27c54facfe374bb15f9.

On the two exposed checks the fallback restored 19 errors on 5260101 and kept the 24-bit repair on 5260102. Four fresh payloads 5260301–304 with new independent noise 5260401–404 alternate the 4701030 and 4700985 fades and lengths. Only the first reached recovery, with 23 stock and 23 final errors. The other three missed. Fresh independent 5260501–504 produced a single miss, an exact single, an exact dual and a silent null in both arms. No recovery calls there. **Hold this fallback as a comparison only.** No independent gain or integrity qualification.

[Fresh disagreement trace](short526.py) matched audio prefix 555fdf887bd69fbe and the stock output. On 5260301 block 1 the refined word had seven errors. Stock and the quadratic fit selected distinct 23-error words. Truth survived only the refined list, leading its own state, and ranked third under the quadratic fit. The best refined state leader also ranked third on 5260101 and 4701030. It was correct on the first two and had 23 errors on 4701030. Accepting any state leader inside the top eight would worsen that last case by two errors. Reject rank alone as a discriminator.

## Reproduction and handoff

Use [the 525 setup](vote525-results.md) at 124a6b045aa252848eed218554bef0fa45a44acb, simulator source cfe6fb9130ac96556e3358390fef26f396f9be6f and research scripts through 5e5645be149a1c17c0cc00782d81f504a41dbc70. Linux x86_64, g++ 14.2.0, C++17 static -O2 -ffp-contract=off, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Work only in private scratch with the pre, post and capture525 fixtures prepared. Run in order with PYTHONPATH pointing at tests/wid0_integrity. Keep synthetic audio, per-task files and traces outside Git.

```bash
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/clean526.py"
python3 "$PYTHONPATH/trend526.py"
python3 "$PYTHONPATH/route526.py" check
python3 "$PYTHONPATH/route526.py" fresh
python3 "$PYTHONPATH/omit526.py"
python3 "$PYTHONPATH/state526.py"
python3 "$PYTHONPATH/agree526.py"
python3 "$PYTHONPATH/short526.py"
```

The final two diagnostic challenges share the 4701030 fade at −3 dB in 3000 Hz, 450–2550 Hz passband, −75 Hz and −20 ppm. The 4700985 control uses 300–2700 Hz, +75 Hz and +20 ppm. SHORT at 9600 samples/s, 0.5 Hz two-sigma fading, eighth-order filter per edge. The 4710365 channel has 0.5 ms separation, +6 dB second path, positive offsets and 450–2550 Hz passband. Fresh independent sets use ±75 Hz and ±20 ppm, 450–2550 Hz and real-first draws. The dual cases there use 1 ms and equal powers. This is a selection-enriched diagnostic. No single-pass cost claim, release or on-air test.

[The prior pool accounting](order523-results.md) remains unchanged. The 240 cells in #39 reconcile again to 20,720 primary pairs, 108 gains, one exact-to-wrong loss and 0/192 null deliveries. Private exports remain on the controller. Verify both digests, task lineage and bridge discrepancies with pool_gate.py before interpreting receipt-level outcomes. No new request.

Until then, compare 5260301, 5260101 and 4701030 block 1 using the saved short526.py setup. In all three the best refined state leader ranks third under the full quadratic fit. Only the first two are correct. Identify the two higher-scoring candidates, their start states and pass membership. Test whether the leader beats both rivals on held-out observations. Split the 40 Walsh intervals into four interleaved folds. Fit the same quadratic gain per word on the other three folds, excluding a pulse guard on both sides of omitted samples. Sum held-out residual differences across folds. Freeze a rule before new draws. Require both comparisons to favor the leader, otherwise preserve stock. Use 5250108, 5240504, 5260102 and the correct refined controls for calibration checks only. If the distinction survives, test fresh payload and noise draws plus independent paired bursts and nulls. Keep the 4806902 repair, marker controls, five regressions, four 471 repairs and 4710427. Require fresh independent activated gains without exact loss, newly wrong delivery, worsened block or null acceptance. Keep references diagnostic. Reserve large panels for Sindri.

# WID 0 SHORT · Filtered preamble and neighbor-based gain estimates

December 24, 2026. Keep factor 2 and the original parser. No automatic correction, pending recovery or EOM insertion. These are private synthetic offline diagnostics. All repairs on cases used for development are **exposed**. The fresh checks below test distinct rules and must stay separate.

## Filter distortion can mimic a second path

[passband533.py](passband533.py) uses two 65-tap SRRC pulses, with the simulated causal eighth-order high and low edges applied between them at the estimated carrier. Align each response on its integer peak and interpolate cubically. Compare the nominal response, the known band for diagnosis, and a blind selection among nominal, 300–2700, 450–2550 and 300–2350 Hz. After receiver lock, select the band separately for each model using training samples only. Both models use ±1 sample timing in 0.25 steps and complex gains per frame. The dual model shares one signed lag of magnitude 8–31 samples across frames. Both use the same 944 samples after trimming 104 from each end, holding out each quarter with a 32-sample guard. Require four identical lags and positive improvement in every quarter. Check projections against direct least squares.

The known and blind arms agreed on all 13 **decisions**, including rejections. The nine original cases all used 450–2550 Hz. The false +8 on single-path 5310209 improved nominal residuals by 0.148, 0.317, 6.553 and 4.824 per thousand. With the selected filter, all four improvements became negative. [control533.py](control533.py) removed the filter with the same payload, channel, noise and receiver lock, compensating six samples of peak delay. The nominal model then rejected with gains −2.043, −2.228, −3.573 and −1.487. The other two singles rejected with or without filtering. This supports a filter effect on this recording. It does not establish a false-alarm rate.

Each quarter shows held-out residual energy for one/two paths, in thousandths of total retained preamble energy. Lags are in receiver samples. A dash means rejection. The last four rows are controls.

| Case | Nominal decision | Blind lags | Q1 | Q2 | Q3 | Q4 | Blind decision |
|---|---:|---|---:|---:|---:|---:|---:|
| 5310209 | +8 | -14, -20, -21, -22 | 143.65/146.80 | 120.89/122.91 | 130.80/134.98 | 133.55/135.56 | — |
| 5302207 | — | +28, -28, -28, -28 | 135.34/139.69 | 140.83/142.69 | 167.58/164.95 | 142.23/143.01 | — |
| 5311203 | -10 | -10, -10, -10, -10 | 143.61/132.69 | 181.13/158.16 | 154.79/137.62 | 170.14/161.08 | -10 |
| 5320602 | -10 | -10, -10, -10, -10 | 155.71/142.01 | 147.97/141.83 | 147.66/137.13 | 176.37/155.91 | -10 |
| 5320603 | -10 | -10, -10, -10, -10 | 140.26/128.87 | 137.56/127.88 | 141.47/129.70 | 133.04/122.08 | -10 |
| 5321201 | — | +10, +10, +10, +10 | 141.70/125.74 | 128.08/110.22 | 121.40/108.14 | 107.98/102.00 | +10 |
| 5321202 | — | +9, +10, +9, +9 | 167.00/136.71 | 211.57/192.58 | 133.85/148.20 | 167.43/148.86 | — |
| 5321203 | -10 | -10, -10, -10, -10 | 126.24/123.64 | 139.96/134.19 | 130.49/123.80 | 122.74/119.17 | -10 |
| 5321204 | +8 | +10, +10, +10, +10 | 131.46/126.29 | 124.61/118.18 | 144.68/138.08 | 105.22/101.34 | +10 |
| 5310204 | +10 | +10, +10, +10, +10 | 162.03/100.44 | 163.75/87.03 | 201.07/105.36 | 186.05/94.73 | +10 |
| 5320606 | +11 | +10, +9, +10, +9 | 182.05/163.01 | 173.52/162.30 | 176.13/170.95 | 209.93/185.31 | — |
| 4806902 | — | -19, -19, -19, -19 | 145.56/130.55 | 160.38/131.14 | 170.44/125.74 | 148.10/119.58 | -19 |
| 5270602 | — | +27, +12, +12, +13 | 196.18/200.29 | 218.64/222.14 | 238.46/240.15 | 244.33/241.95 | — |

Trimming 180 instead retained the two −10 repairs but lost lag agreement on 5321203 and 4806902. [replay533.py](replay533.py) leaves native measured delays alone. With no native delay, require either a single complete alternate-boundary correction winning all three local predictions, or a weak stop with an agreed prefix except possibly the immediately preceding alternate block. In the latter case check both predictive models, the affected words together, downstream disagreement, length and natural parser completion. The auxiliary decode never supplies the payload.

Exposed replays corrected 22 errors on 5311203 (256 exact bits), recovered 5320602 at −10 with blocks 5 and 6 together (440 exact, avoiding the harmful −11), and recovered 5321201 with +10 at block 5 (280 exact). Block indices start at zero. 5321202 failed the lag test and 5321203/04 failed prefix checks. 5320603 and 4806902 stayed exact, 5270602 stayed wrong. 5310204 and 5320606 retained native decisions.

## First three bounded tests

Require a fresh exact gain, no exact losses, no newly wrong or worsened payloads, untouched neighbors and no null delivery. Each test compares the original decode and its own proposal on identical audio. E/W/M counts include the null as missing. Shape selection uses channel envelopes before any decode. No screen is extended.

- [Missing native delay](challenge533.py), frozen at cb52eba00b3578c8e7c84bd42fb5167300637367. Select six duals from 256 envelopes with 0.5/1/2 ms, relative powers −6/0/+6 dB and all three bands. A 0.5 ms echo is outside the lag search. Payloads 5330301–09 include two singles and a null. Both arms 2/1/6. Seven signals identified WID, one single and the null did not. The identified single rejected a second path. Zero edits.
- [One-sample adjustment](adjust533.py), frozen at dc0f147afa546019054aca20b45cd431c7fd99d2. Four 2 ms duals from 192 envelopes plus single and null, 5331201–06. Both arms 0/0/6. Two prefix vetoes, two spacing vetoes and two without WID. Zero edits.
- [Neighbor-only gains](isolate533.py), frozen at f9692f7d4d115c7f21e0e8207f7643dc979e554f. Four 1 ms duals from 192 separate envelopes plus single and null, 5333201–06. Both arms 3/2/1. The single stayed exact and null silent. No prior recovery may be overwritten. Require one isolated disagreement, two complete neighboring payload blocks, no native delay and quality in [0.25,0.32). All three timings must agree with positive explained energy. Zero edits.

**Decision.** None met the fresh gain requirement. Zero edits cannot establish safety or benefit. No fleet inference, parameter retuning or expansion of any screen.

## Exposed weak stops

[template533.py](template533.py) reconstructs the native nominal Walsh bank to absolute tolerance 1e−12 and switches generation and scoring independently. [weak533.py](weak533.py) compares the selected leaders against both sets. On 5330305 block 2 both native −18 fits lost unanimity. At −19 the parser recovered 384 exact bits and all six predictive margins against the leader union were at least 11.929 per thousand. On 5330304 a narrow vote would recover 320 bits, but an early competitor beat it and block 5 disagreed outside the proposed edit. Keep the veto. 5310204 had no common winner and 5320606 lacked lag consensus.

## Why 5330301 delivered 17 bad bits

Block 3, quality 0.258152, lost the alternate-boundary vote. The first pass had 25 errors and the refined pass 17. [bypass533.py](bypass533.py) found the true word absent on all three nominal +8 lists and present only on the early +10 list. Neither changing pulse generation nor scoring alone or together selected truth. [rank533.py](rank533.py) compared 5,220 projected words. Quadratic gains fitted separately per word ranked truth 3/5/39 nominal and 3/3/69 filtered across early/center/late. Winners had 13/13/18 errors. Local CPU for the quadratic scoring step alone was 1.53/1.91 s in one observation. All six guarded predictive margins against the strongest shortlisted competitors were negative. Only gain estimation held out samples. Word selection saw the block.

[noise533.py](noise533.py) fixes +10, lock, opponents and timing. The audio digest, stock output and +10 block trace matched. Recombining clean and noise contributions gave maximum complex error 1.27e−14 or less. Compare truth with the fixed 13-error center rival, leaving out one guarded Walsh symbol at a time. Numbers are rival loss minus true loss per thousand of test energy. Positive favors truth. Different test energies preclude comparing magnitudes across clean and noisy test columns.

| Gain fit / test | Local early, center, late | Quadratic early, center, late |
|---|---|---|
| Clean / clean | 385.740, 394.392, 316.215 | 367.093, 375.936, 301.998 |
| Clean / original | 4.766, 6.200, 5.953 | 5.675, 5.844, 3.967 |
| Original / clean | 324.189, 351.995, 308.659 | 434.939, 465.995, 405.474 |
| Original / original | −10.991, −13.903, −16.410 | −4.587, −6.733, −10.071 |

Using each of four independent draws (5332001–04) for the fit alone, test alone or both restored all six signs against that rival. Against the late 18-error rival, one control fit on the original test still lost all three local comparisons. The pairing matters here. This experiment cannot separate colored noise from selection of a rival on the same recording. Neither clean data nor replacement noise is a receiver input.

[flank533.py](flank533.py) estimates two linearly varying complex gains using only the nearest quarter of each agreed adjacent decoded block. Nominal and filtered lists plus the original passes compete on the central block. Its waveform still drives candidate generation and selection. On 5330301 truth ranked first of 5,222 at all three timings, ahead by 1.267/1.457/0.266 per thousand. Original parser replay yielded 216 exact bits at unchanged EOM. It also confirmed exact 5320603. The unrestricted method failed on 4806902 with 13/13/18-error winners and negative explained energy. Preserve prior recovery. 5311203 lacks agreeing neighbors and 5270602 lacks lag consensus.

## Two bypasses and a separate native-delay check

[adjacent533.py](adjacent533.py) traces the two wrong deliveries from the third test after unblinding. On 5333202, block 2 had 22 errors on the first pass and none after refinement. Block 3 had 21 then 19 and lost the alternate-boundary vote at quality 0.266248. The isolated-disagreement test rejected the pair. Native lag was +11 and preamble estimates were +10/+10/+9/+10. Across +9/+10/+11, per-word quadratic gains and adjacent gains from either pass all confirmed block 2 and ranked the correct block 3 first at every timing. Changing only block 3 restored 448 exact bits. On 5333204 block 6 both passes had 21 errors. Quality 0.335619 exceeded the recovery ceiling. At native +10 both methods ranked the true word first of 3,916 on all timings and replay restored 320 exact bits.

[contest533.py](contest533.py) uses native lag, a stable non-nominal dual filter, per-word quadratic gains and neighbor interpolation separately from first and refined passes. Require the same unique positive winner for all nine comparisons. The two neighbor fits coincide if both flanks agree. These are correlated checks. Six separate archived exact controls stayed exact. Five vetoed and 5302206 confirmed. [native533.py](native533.py) requires one proposed change across complete interior disagreements with quality in [0.25,0.40), zero previous edits, unchanged parser endpoint and all other bits unchanged. It recovered both exposed cases, preserved 5333201 and 4806902 and left 5270602 untouched.

The fourth, separate check froze at 543afc212d5db5e0d2b04b9fde3e018c8144448e. Two 1 ms duals selected from 128 disjoint envelopes plus a single and a null, payloads 5334201–04. Both arms 2/0/2. The exact dual and single had no eligible interior block, the null stayed silent and 5334201 stopped at block 3. No gain or loss. Keep this rule inactive.

**Post-hoc distinction.** 5334201 had a weak stop at quality 0.246850 with 18 first-pass and 23 refined errors. Native and all four preamble estimates agreed at +10. Replaying the older weak533 diagnostic recovered 472 exact bits with no observed outside disagreement and minimum predictive margin 57.742 per thousand. This was outside the frozen delivered-word rule. It is not a fresh gain.

## Handoff and Sindri

Test whether an **unchanged** measured delay with four matching preamble lags, the same dual filter in all folds and an agreed prefix can support a weak-stop correction. First audit the entire projected union against the smaller leader set on 5334201, 5330304, 5330305, 5310204, 5320602 and 5320606. Rank by quadratic fit and directly recheck close rivals on all three guarded grids. Inspect both sides through natural EOM. Require no outside pass disagreement, no edit of prior recovery or partial words and no marker changes. Preserve 4806902 and veto 5270602. A wrong release rejects the proposal. If safe on exposed cases, freeze a distinct small test with disjoint paired controls. Do not expand the inactive screens. No production change or pool submission.

[PR 37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. [Issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39) reports 709 accepted per target on ARM64 1797937986617265974-5b62a1cffd6c and x86_64 1797937986260701216-dab1de69df6b. Controller totals in that order are 18.30/7.15 CPU h, 28/54 min and 27.4/22.6 MiB peak. Of 144 shared cases, 59 differed and 32 changed outcome. Independent arithmetic on 240 posted cells using [the frozen exclusions](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md) gives 10,368 + 10,352 fresh pairs with 62/46 gains, 1/0 exact losses and 1/0 new wrongs (the same ARM case). Zero of 192 noise controls delivered. Reject L. This is an aggregate check. Private task exports are still needed for receipt, bridge, cost and payload verification with pool_gate.py and payload_audit.py. [Issue 34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) remains separate, 25 tasks per target.

## Reproduction

Start from research parent 2ead7776cbbba8f88fc9a6e509bf123e409da301 and the [532 prerequisites](probe532-results.md#reproduction). Modem source cfe6fb9130ac96556e3358390fef26f396f9be6f. Use the research tests/wid0_integrity directory as PYTHONPATH in private scratch outside Git. Reuse completed captures. Linux x86_64 AMD EPYC 9V74, GCC 14.2.0 C++17 -O2 -static -ffp-contract=off, -pthread for probes, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Simulated 9,600 samples/s, −3 dB relative to 3 kHz, 0.5 Hz Doppler, ±75 Hz and ±20 ppm with paired signs. Each cases() fixes channel, payload, noise, draw order and passband. Keep raw data, binaries and traces private. For a clean reconstruction run once in order, skipping completed stages on resume.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/passband533.py"
python3 -c 'from passband533 import *; [print(s,evaluate(read(s),trim=180)["blind"]) for s in CASES+CHECKS]'
for stage in control replay challenge bypass template weak rank; do
  python3 "$PYTHONPATH/${stage}533.py"
done
python3 -c 'from weak533 import native_comparison; native_comparison()'
python3 "$PYTHONPATH/adjust533.py" check
python3 "$PYTHONPATH/adjust533.py" fresh
python3 "$PYTHONPATH/noise533.py"
python3 "$PYTHONPATH/flank533.py"
python3 "$PYTHONPATH/isolate533.py" check
python3 "$PYTHONPATH/isolate533.py" fresh
python3 "$PYTHONPATH/adjacent533.py"
python3 "$PYTHONPATH/contest533.py"
python3 "$PYTHONPATH/native533.py" check
python3 "$PYTHONPATH/native533.py" fresh
python3 -c 'from weak533 import trial; trial(5334201)'
```

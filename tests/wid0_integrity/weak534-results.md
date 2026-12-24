# WID 0 SHORT · Weak stops and partial corrections

December 24, 2026. Retain stock factor 2. The measured-delay weak-stop rule recovered three archived messages, including the exposed starting case. It made zero edits on six disjoint cases and zero on a separate noise substitution check. It failed the fresh gain requirement. A substituted noise draw exposed a different failure in a delivered word.

## A correct EOM with 19 bad bits

[redraw534.py](redraw534.py) fixed channel, payload, frequency, clock and audio band while changing the additive noise stream. On payload 5310201, channel 5310171, the original noise 5310301 produced a stop at block 1 with quality 0.23364. Noise 5340702 raised quality to 0.27703, inside native recovery. The first pass, refined pass and recovery had 22, 28 and 19 errors respectively. Stock delivered 160 bits with a correct end position. Discarding the partial correction in favor of refinement would cost another nine bits. This failure was already in stock and the weak-stop experiment left it untouched.

[override534.py](override534.py) found truth absent from both native and wider candidate banks. The six lists from the Walsh projection (nominal and matched pulses at three timings) each contained truth. At the measured +10 samples the union with the passes and existing banks contained 7,738 words. Fitting two quadratic complex gains separately per word and estimating two linear gains solely from the agreeing neighboring blocks each ranked truth first on all timings. All six margins exceeded 13.7 per thousand. Preamble folds chose +10/+10/+9/+9. At +9 the union had 8,501 words and the minimum margin exceeded 10.1 per thousand. Substitution of the common winner in the original parser gave 160 exact bits at either spacing. These are two diagnostic replays of one exposed message.

On protected 4806902 the native recovery removed all 17 refined errors. Per-word fitting kept that correct word at −20 and −19. Neighbor-only gains ranked it 661st or worse at every timing and selected words with 20–22 errors. Disagreement protected the stock delivery. On single-path 5270602 the native correction reduced 18 errors to eight. Its true word occurs in the wider bank, but all six prediction ranks exceeded 500 at −8 and the dual filter split 2/2. Preserve the veto. Candidate omission and misranking require different tests.

## Measured-delay decision

[audit534.py](audit534.py) requires a missing EOM at a weak SHORT stop, a complete agreed prefix, no earlier changed recovery, a measured delay, identical signed lag in all four blind folds and one stable non-nominal two-path filter. It ranks all projected candidates and original passes with [rank533.py](rank533.py). The direct guarded checks first cover both sets of leaders, original passes and the best eight candidates per timing. A unique new word must win on all timings with positive predictive scores. For diagnosis only, the audit also prints scores behind failed lag checks.

[complete534.py](complete534.py) tests every candidate with both guarded fits. It accumulates complex normal equations by Walsh interval, excludes the interval and both guards and uses either the nearest two intervals on each side or all other available samples for quadratic training. It checks winners, runners-up and fixed sentinels against direct least squares within 1e−10. Only gains are held out. The lists depend on the entire waveform. [weak534.py](weak534.py) additionally requires clean agreement outside the edit through natural EOM, a complete corrected payload block, matching payload bytes between trace reconstruction and parser, and the original marker in the decoded stream. No transmitter label selects the word. The reader compares truth afterward.

| Exposed case | Observed decision |
|---|---|
| 5334201 block 3 | +10. Correct word first of 4,292 on all three quadratic fits and six guarded checks. Original parser recovered 472 exact bits. |
| 5330304 block 1 | −10. Correct word first on all quadratic fits, local ranks 113/2/2 among 5,416. Reject. |
| 5330305 block 2 | Native −18 disagrees with −19. Late quadratic winner had 21 errors at −18. |
| 5310204 block 3 | Native +9 disagrees with +10. Local shortlist winners had 23 errors. |
| 5320602 block 6 | Missing native delay, preceding block already disagreed. |
| 5320606 block 1 | Native +11 lacked consensus. Late quadratic truth rank 1,043. |
| 4806902 and 5270602 | Already delivered. The rule leaves both prior edits alone. |

On 5334201 the original competition had minimum predictive advantage 57.742 per thousand. With the larger set, the local margins were 18.566804, 14.399234 and **0.003435** per thousand. The quadratic predictive margins were 35.353994, 31.961323 and 14.764370. [margin534.py](margin534.py) kept the strongest local competitor per timing fixed. Increasing the guard from 21 to 22 grid samples flipped the late comparison to −0.13931 against a 20-error rival. Excluding one fold contribution at a time flipped it in 15 of 40 omissions. Holding out adjacent pairs gave −1.84586 and −1.64616 at the two phases. These comparisons diagnose sensitivity, without choosing a new guard.

## Separate checks

- **Disjoint test.** Frozen at 70067906c335f1ca045a9007e9dbab96089015e2. From 384 channel envelopes select four 1 ms equal-power fades by path magnitudes before decoding. Channels 5340267, 5340298, 5340003 and 5340002 targeted blocks 6, 2, 4 and 2. Quality was 0.293, 0.343, 0.351 and 0.364. All four were already exact. Single 5340505 lacked native delay and null 5340506 lacked WID. Both arms had 4 exact, 0 wrong, 2 missing. There were zero eligible dual stops. This check provides no estimate of safety conditional on activation.
- **Archive.** [archive534.py](archive534.py) found ten other measured weak stops meeting the prefix and pass requirements. Four failed the preamble, four failed ranking. 5310201 recovered 160 exact bits with 4,314 words and 5331204 recovered 352 exact bits with 5,235. Their smallest margins were 4.768288 and 4.498354 per thousand. The latter replaced a 10-error refined word at −19. Both retained positive margins against the fixed local rivals over all five guard settings and both adjacent-pair phases. Across the selected archive, 473 complete payload blocks with all three words agreeing had zero errors. Of 63 blocks with disagreement, 24 contained errors. Blocks share channels and selection history. Agreement is a diagnostic guard, with no independent population bound.
- **Noise substitution.** Frozen at c70f76dd4217dbed0af7c0a874f0efca64a66c7a. Noise 5340701–05 on 5334201, 5310201, 5331204, 5330304 and 5311209 respectively, plus fresh null 5340706. One stock wrong, five missing on both arms. On the two other previously repaired stops the native lag stayed +10 and −19, but the folds split +9/+10 and −19/−20. The 5330304 delay disappeared. The single failed prefix and preamble checks. These are paired sensitivity checks on selected channels.

## Previously changed blocks

Screening the cached single-arm stock traces for one native edit, a complete interior word, and agreeing neighbors on both sides found five further cases. The same diagnostic as on 5310201 used the native spacing. In a split filter vote, the modal template is descriptive only and the decision vetoes. All five retained their original outcomes.

| Payload | First/refined/native errors | Result at the native lag |
|---|---|---|
| 4700985 | 22/28/22 | Single path. Split filters and inconsistent rankings. |
| 4710175 | 19/0/22 | Destructive override. Both models ranked truth second late and first otherwise. |
| 5291602 | 25/19/17 | All six picked truth but the dual filter varied across folds. |
| 5301202 | 18/26/0 | Both estimates confirmed the beneficial override. |
| 5301204 | 20/24/18 | All three per-word fits picked truth. Neighbor estimates ranked it 1,653/1,287/1,091. |


[agree534.py](agree534.py) tested whether the word-specific local and whole-block guarded estimates could replace the neighbor gain vote. Require a stable dual filter, a single winner across three direct quadratic fits and all six guarded predictions, positive scores and strict margins above 1e−10. Compare native, wide, projected and pass candidates on the same measured timing grid. The three timing samples share the signal. Do not treat these votes as independent replications.

- On 5301204 the correct word beat 8,076 other candidates on all nine comparisons. Replaying block 2 recovered 184 exact bits and removed 18 errors. On 5310201 with noise 5340702 it also recovered all 160 bits.
- On 4806902 local early and center chose the 17-error rival. Withholding the edit preserved the original 136 exact bits. 5301202 confirmed stock. The diagnostic on 4806902 included a neighbor crossing EOM. The later challenge requires full payload neighbors.
- On 4710175 the correct refined word ranked first on all three guarded quadratic scores but 55th, 167th and 1,549th on guarded local scores. Stock's 22-error override survived. 5291602, 5270602 and 4700985 lacked a stable dual filter.

### Delivered-word validation

[delivered534.py](delivered534.py) froze at 84f1596d65b234a573243628d1caf93383e29050. Require a single edited word with two complete agreeing neighbors. Two new 1 ms equal-power channels (5341093 and 5341154) selected by envelope from 192, one single and one null produced 2 exact, 0 wrong and 2 missing in both arms. The separate 5301117 and 5310171 channels with new payloads and noise produced 1 missing and 1 exact. Payloads 5341201–06, noise 5341301–06 except null 5341194. No stock edit qualified. Keep the proposed change disabled. The disjoint cases tested the entry conditions only.

On channel 5310171 the original stop became a wrong 160-bit delivery with changed noise and an exact 160-bit delivery with new noise and payload. On the latter, quality 0.31906 admitted native recovery and the refined word was already correct. The further change of both noise and payload prevents isolating their individual effects.

### Matched delay comparison and next test

On channel 5301117 the new payload 5341205 and noise 5341305 produced a weak stop at block 2 (quality 0.19887, first/refined errors 19/14). [spacing534.py](spacing534.py) compared native +11 against all four preamble folds at +10. Each local list contained truth, but the two unions had different sizes (5,574 and 5,013). Repeating the comparison with the **same 7,623 words, identical samples, timing offsets, guards and 450–2550 Hz filter** isolated spacing. The correct word ranked first in eight of nine scores at +11, but only 47th on late local prediction (−10.1021 per thousand). At +10 it ranked first on all nine, with a minimum advantage of just 0.1580 per thousand. A post-hoc +10 replay recovered all 184 bits without outside disagreement. The fixed rule withheld it because of the spacing mismatch. This is an exposed case.

**Decision and handoff.** Neither rule qualifies for promotion. Keep factor 2, preserve native recovery, leave weak-stop resumption disabled and avoid extending these screens. The unresolved question is whether an independently estimated fractional path delay makes late local prediction reliable. Begin from spacing534.common on 5341205 and 5330305. Freeze the union from the two integer lags. Use fractional translations of the filtered pulse on a quarter-sample grid between them. Estimate spacing on preamble training chips only, then score the fixed candidates at the selected spacing with the original guards and with a one-grid-sample wider guard. Use the first and last timing separately. Check 5334201 and 5330304 for fragility, 5310204 and 5320602 for damage outside the edited block, and 5320606 for a wrong release. Preserve 4806902 and veto 5270602. Require stable guarded leadership, complete payload words and natural EOM without any outside disagreement before a distinct disjoint control test. Keep labels out of selection. Reserve large validation for Sindri.

## Sindri and evidence boundary

The December 24 check of [PR 37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still supports rejecting L. The controller reports 709/709 per architecture on ARM64 1797937986617265974-5b62a1cffd6c and x86_64 1797937986260701216-dab1de69df6b. It reports 59 decode discrepancies and 32 outcome differences among 144 shared pairs, CPU 18.30/7.15 h, request times 28/54 min and peak task RSS 27.4/22.6 MiB. Re-summing 240 published rows under the [frozen exclusions](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md) gave 10,368 + 10,352 primary pairs, 62 + 46 exact gains and a single ARM64 exact loss to wrong. All 192 noise cases stayed missing. The [earlier study](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) reported 25/25 on each. The private exports still reside on the controller. Run pool_gate.py on verified task directories when available, compare both digests and investigate the bridge before interpreting gains. Aggregate arithmetic cannot verify receipts or waveform identity.

## Reproduction

Research parent c677da59e6bc48adbb1d432808e90e2cf15506d9. Use [the 533 prerequisites](passband533-results.md#reproduction) with modem source cfe6fb9130ac96556e3358390fef26f396f9be6f. Reuse private scratch and avoid rerunning older panels. The 534 run used Linux x86_64 Xeon Platinum 8573C, GCC 14.2.0 C++17 -O2 -static -ffp-contract=off, -pthread for probes, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Baseline rescue528/probe SHA-256 c020cdefd0f8372db9a28a3dee06b9349f12c1bc3a704e84094f2239cf64e706. The two scoring passes over 4,292 and 5,416 projected candidates took 3.59 and 4.66 Python CPU seconds respectively for guarded scoring alone. The full 5334201 eligibility, ranking and verification path took 7.85 Python CPU seconds reusing a cached replay. Single observations, no receiver latency inference.

Synthetic SHORT at 9,600 samples/s, −3 dB relative to 3 kHz, 0.5 Hz Doppler, paired ±75 Hz and ±20 ppm. weak534 uses 450–2550 twice, 300–2700 and 300–2350 Hz, payloads 5340501–06 and noise 5340601–05 plus null 5340386. delivered534 uses 450–2550 Hz. Both scripts fix shape, sign, path power, payload, control and noise selection before any decode. The selected cohort is conditional on fading and does not estimate general performance. Retain captures and logs outside Git.

Run once with PYTHONPATH pointing at the absolute tests/wid0_integrity directory. Skip completed stages on resume. Where the isolated redraw uses the Walsh table, preload it before changing directories as in the checked-in scripts.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/audit534.py"
python3 "$PYTHONPATH/complete534.py"
python3 "$PYTHONPATH/weak534.py" check
python3 "$PYTHONPATH/weak534.py" fresh
python3 "$PYTHONPATH/archive534.py"
python3 "$PYTHONPATH/margin534.py"
python3 "$PYTHONPATH/redraw534.py"
python3 "$PYTHONPATH/override534.py"
python3 -c 'from override534 import trace
for s,i,d in [(4700985,6,-29),(4710175,4,-10),(5291602,1,-9),(5301202,6,9),(5301204,2,10)]:
    trace(s,i,[d])'
python3 "$PYTHONPATH/agree534.py"
python3 "$PYTHONPATH/delivered534.py"
python3 "$PYTHONPATH/spacing534.py"
```

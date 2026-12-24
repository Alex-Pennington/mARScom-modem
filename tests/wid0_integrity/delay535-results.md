# WID 0 SHORT · Two damaged words at a correct endpoint

December 24, 2026. **Keep factor 2, native recovery and the original parser.** A correct EOM concealed two adjacent corrupt payload blocks. Replacing both with receiver-derived candidates recovered the complete payload in diagnostic replay. Neither of the two frozen experiments demonstrated a fresh gain. Neither qualifies for promotion.

## Where the wrong delivery came from

Seed 5350501, channel 5350095, noise 5350601, had a 352-bit payload and a correct marker. The frozen missing-EOM rule preserved this stock delivery. The following investigation used its outcome, so all repairs below are exposed. Blocks are zero-based.

| Block | Quality | First / refined / final bit errors | Observed mechanism |
|---|---:|---:|---|
| 4 | 0.266765 | 25 / 17 / 27 | The alternate boundary flag was set. Native recovery replaced the refined word. Neither logged candidate bank contained the correct word. |
| 5 | 0.321058 | 18 / 26 / 26 | The alternate flag was set here too. Quality exceeded the 0.32 cutoff. No recovery bank ran. |

[adjacent535.py](adjacent535.py) held the samples fixed. The four preamble estimates were −10, −9.5, −9.75 and −10 samples. On each block the correct word ranked first for every combination of those three distinct spacings and three timings under quadratic gain fitting. The fixed unions included both integer projection banks at −10 and −9, all three passes and any existing recovery lists, giving 10,519 and 3,962 words. The original parser gave the same endpoint in every intervention. The replay asserts that all payload bits outside the requested changes stay identical.

| Intervention | Errors in block 4 | Errors in block 5 | Delivery |
|---|---:|---:|---|
| Stock | 27 | 26 | Wrong |
| Undo override only | 17 | 26 | Wrong |
| Center winner at −10 for block 4 only | 0 | 26 | Wrong |
| Center winner at −10 for block 5 only | 27 | 0 | Wrong |
| Both center winners | 0 | 0 | Exact |

Undoing the override saved ten errors without repairing the frame. Correcting block 4 alone left block 5 unchanged. These interventions isolate the two contributions at the parser input. They do not establish independent propagation errors or justify changing the quality threshold.

## Fractional delay and guarded prediction

[delay535.py](delay535.py) first fits the blind integer delay and audio filter on preamble chips only. Within the winning filter it refines by up to one sample in quarter steps, independently on each training complement and the whole preamble. The 944 interior samples are split into quarters with 32-sample guards. The receiver lock is shared. [rank535.py](rank535.py) projects at both integer endpoints with nominal and matched pulses, then holds the union, timing samples and support fixed. It checks the spline against the original integer template within 1e−12. It limits fractional payload models to the specified interval and also tests the consensus integer or full-preamble integer. This does not score every intermediate lag indiscriminately.

| Exposed case | Fixed words | Observation |
|---|---:|---|
| 5341205, +10 to +11 | 7,623 | Late local truth margin per thousand with original / wider guard was +0.158 / +0.316 at +10, −0.725 / −0.561 at the full-preamble +10.25, and −2.874 / −3.331 at +10.5. Rivals at the latter two delays had two and 20 errors respectively. |
| 5330305, −19 to −18 | 8,179 | At −19 a five-error rival won early local prediction under both guards. The late comparison favored truth. One fold estimated −19.25 outside the interval. |
| 5334201, +9 to +10 | 5,642 | At +9.75 the late margins improved to +2.531 / +2.376 from +0.003 / −0.139 at +10. |
| 5330304, −11 to −10 | 8,109 | Early local truth ranks at −10 were 148 and 134. At −10.25 they fell to 252 and 226. |

**Reject fractional delay alone as a stability fix.** All folds of 5341205 favored a second path over one. Against the integer fit, refining the delay helped only two held-out preamble quarters. A better training fit need not improve prediction.

[mix535.py](mix535.py) averages local and quadratic normalized prediction scores equally. Require the same positive uniquely leading word on all three quadratic fits, all guarded quadratic predictions and every combined prediction across timings, both guards and the selected delay set. The guards are those recorded by the receiver and one grid sample wider. Held-out intervals exclude gain training only. The lists still see the signal. These comparisons share data and are not independent replications. Require a new word, one stable two-path filter and integer delay, positive preamble gain in each fold, a measured lag within one sample, an agreed prefix and no existing changed recovery. Confirm complete payload coverage, unedited marker and full outside agreement through natural EOM.

- Exposed repairs were 184, 384 and 472 bits on 5341205, 5330305 and 5334201. Minimum winning margins per thousand were 4.512, 1.543 and 7.306. The rule left correct 4806902 and wrong single-path 5270602 alone.
- Diagnostic center-only replays behind vetoes illustrate the risk. Correcting only the stop on 5310204 exposed 23 errors in block 4. On 5320602 it exposed 19 errors in earlier block 5. Replacing both 5 and 6 yielded 440 exact bits, but 5 failed the ranking test. On 5330304 the 320-bit replay was exact despite later disagreement. On 5320606 the +9.5 center winner yielded 248 exact bits while the late quadratic winner had 24 errors. Keep the vetoes.

## Frozen experiments

Each screen used four disjoint synthetic duals and one single and one noise control. The two screens use different receiver rules and separate seeds. No resampling or extensions. Require a fresh exact gain, zero new wrong deliveries or lost exacts, unchanged controls and no delivery from noise. The adjacent-word check also rejects any worsened block.

1. [Weak stops](hold535.py), frozen at c2cf94ea9443753c1c09de0b4765affd6160acff. Stock and experimental each had **0 exact, 1 wrong, 5 missing**. 5350501 was already delivered. On 5350502 both selected delays agreed on a correct new block 1, then the parser stopped at block 5. On 5350503 the first tested spacing selected a word already in the passes. 5350504 lacked measured lag. Single 5350505 failed prefix agreement and 5350506 was noise.
2. [Adjacent words](double535.py), frozen at aaf0a9ae2487df3335d3671d27261e0603940695. Both arms had **4 exact, 0 wrong, 2 missing**. No changed native recovery triggered the new check. This gives no conditional safety estimate. [pair535.py](pair535.py) requires exactly two adjacent disputed complete interior words with one native overwrite, stable preamble evidence and unanimous per-word scores at native timing and spacing before applying either change. In the archive it restored 5350501 with minimum margins 3.220 and 42.051 per thousand over 8,069 and 3,256 words. It preserved correct block 1 while removing 18 errors from block 2 on 4700784, restoring 280 bits. The tests retained 4806902 and 5333201, left 5270602 unchanged and withheld 4710436, 4700202 and 5311204.

[Correct neighbor control](protect535.py). Fresh 5351501 had 23 and seven first-pass errors in blocks 7 and 8, both fully corrected by refinement. Stock detected no lag. Only two preamble folds favored two paths and the blind filter split. Stressing the captured samples with both proposed filter-delay pairs still ranked the correct words first on every quadratic fit among 6,185 and 6,801 words. This post-hoc ranking check made no edits.

## Two stops and a correct refined word

[cascade535.py](cascade535.py) found that the second stop of 5350502 had 20 first-pass and 19 refined errors. The center fit picked truth among 9,283 words at +18.75 and +19. Minimum combined-rule margins were −4.275 and −5.959 per thousand. A diagnostic center-only override at both stops yielded all 352 bits with unchanged intervening blocks, no outside disagreement and a natural marker. It remains vetoed. On 5350503 the first pass had 26 errors and refinement had zero. Allowing that original refined word to proceed gave a clean 400-bit replay. Both were examined after the frozen result.

[Existing-pass survey](pass535.py). Among eligible exposures, all three tested spacings for 5302203 supported the existing refined word. Its smallest margin per thousand was 3.146 and the parser yielded 152 exact bits. Both spacings for 5350503 supported refinement, with a minimum of 17.572. On 5300401 both supported the first pass instead. These checks are post hoc and omit comparisons already resolved by the earlier full rankings.

[Split marker audit](tail535.py). On 5300401 the resumed parser emitted 480 bits before stopping. All 456 payload bits and the first 24 marker bits were correct. In block 11 the first pass missed six payload and 11 marker bits, but refinement fixed all of them. Block 12 stopped at quality 0.170878 before emitting anything. Of the final eight marker bits, the first pass missed three and refinement missed five. Do not synthesize the suffix or infer a delivery from the prefix.

## Decision and handoff

Keep both rules disabled. The new question is whether the existing refined word can be confirmed safely when the native weak-stop check rejects it. Start with 5350503 and 5302203. Hold the projected lists and observations fixed and test whether gains fitted only on the agreeing preceding block predict the refined word versus the first pass and strongest projected rival. On 5300401 require a missing outcome even if the first pass wins. Use 5350502 block 5 as a neither-pass control and preserve the veto on 5310204 and 5320602. Keep 5350501 and exact 5351501 as adjacent-block checks. No marker or partial-block changes. If a receiver-only distinction survives, freeze a separate small paired check with disjoint channels, single-path and noise controls. No extensions of either inactive screen. Large statistical validation remains reserved for Sindri.
## Reproduction and limits

Research parent b1cbfb5862e53f5a3eb29a375e7135adc009aa78. Use the [previous private trace and build prerequisites](weak534-results.md#reproduction) with cfe6fb9130ac96556e3358390fef26f396f9be6f. Linux x86_64 EPYC 9V74, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, GCC 14.2.0. SHA-256 for rescue528/probe c020cdefd0f8372db9a28a3dee06b9349f12c1bc3a704e84094f2239cf64e706, probe530/probe 8b997e662e67a121de90bd0eedc842872ef81623ad08d75a3bfb88dac90a71bd and suffix532/probe 22a79c6c14e66542e21303af44bd4beb160867423371f576c45667132f916d67. The 17 cached full-list timing and guard comparisons used 242.55 Python CPU seconds in total, 9.69–20.46 per block and delay. This omits projection and parser cost. It is unsuitable as a production latency estimate. The first spline attempt on 5334201 exceeded the final sample center. Restricting support to closed sample coordinates fixed the nonfinite input. Every saved matrix was finite.

Both paired screens used synthetic WID 0 SHORT, −3 dB relative to 3 kHz, 9,600 samples/s, equal-power dual paths with 0.5 Hz Doppler, 450–2550 Hz, ±75 Hz with corresponding ±20 ppm. Select by simulated magnitudes only, prior to any decode. Each script uses 384 magnitude sequences to choose four channel draws, without running the modem on the selection set. The first used channels 5350095, 5350294, 5350310 and 5350375 at 1, 2, 1 and 2 ms. The second used 5351085, 5351004, 5351179 and 5351360 at 1 ms. Payload IDs 5350501–06 and 5351501–06, noise 5350601–05 and 5351601–05, null seeds 5350386 and 5351386. Same samples for stock and candidate. This is a conditional mechanism check with no population estimate.

Private scratch only. Set PYTHONPATH to the absolute tests/wid0_integrity path. Preserve existing caches, skip completed stages and keep captures, score arrays and receipts outside Git. From a clean diagnostic directory with the prior dependencies and traces available, run each step once. For 5350504 the ordinary capture skipped the zero-lag preamble. The extra probe verified identical audio digest and stock output before resuming the remaining inputs. Prestage that case as below to avoid the interruption.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/delay535.py"
python3 "$PYTHONPATH/rank535.py"
python3 "$PYTHONPATH/mix535.py"
python3 -c 'from hold535 import capture,cases
from delay531 import profile
args=list(cases())[3]
capture(*args)
profile(args[2])'
python3 "$PYTHONPATH/hold535.py"
python3 "$PYTHONPATH/adjacent535.py"
python3 "$PYTHONPATH/pair535.py"
python3 "$PYTHONPATH/double535.py"
python3 "$PYTHONPATH/protect535.py"
python3 "$PYTHONPATH/cascade535.py"
python3 "$PYTHONPATH/cascade535.py" center
python3 "$PYTHONPATH/pass535.py"
python3 "$PYTHONPATH/tail535.py"
```

## Pool evidence

No new export on the [original report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) or [issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229). The controller reports ARM64 1797937986617265974-5b62a1cffd6c and x86_64 1797937986260701216-dab1de69df6b with 709 accepted per target, 59/144 shared decode differences, 32 outcome differences, CPU 18.30/7.15 hours, peak task RSS 27.4/22.6 MiB and wall 28/54 minutes. Re-summing the published cells under the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md) confirms 10,368 + 10,352 primary pairs, 62 + 46 gains, one ARM64 exact loss to wrong and zero noise deliveries in 192. L remains rejected. [Issue 34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) remains at 25 accepted per architecture. These are aggregate checks only. Where private exports become available, check digests, task identities and bridge first with pool_gate.py, then run payload_audit.py. Do not rerun or enqueue.

# WID 0 SHORT · why the endpoint rule lost a correct delivery

December 24, 2026. **Reject L under the frozen criteria. Keep factor 2.** The controller reported an ARM64 exact-to-wrong transition and unresolved differences on the shared cases. A local x86 diagnostic reproduced the transition by explicitly sequencing two random draws. A one-sample change in the delayed waveform template then restored the correct decision. The experimental exception has yet to demonstrate independent gains.

## Pool evidence and limits

[Issue #39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) and the [detailed PR #37 report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) are controller summaries. Both targets accepted 709/709, exit 0, including passing 432-bit smoke. The controller reports build-change requeues, 18 x86 batches carried once from its predecessor and ARM64 batch-0399 accepted on its second attempt. It reported zero missing or conflicting receipts. Task time, CPU, request duration and peak task memory were 18.42 h, 18.30 h, 28 min and 27.4 MiB on ARM64 and 7.21 h, 7.15 h, 54 min and 22.6 MiB on x86. These costs cover paired decoding. The controller reports P rejected 453 of 664 ARM and 449 of 664 x86 proposals outside bridge and smoke.

| Target | Registered request | Completed request |
|---|---|---|
| ARM64 | 1797937986617265973-6dc3cc6b7c90 | 1797937986617265974-5b62a1cffd6c |
| x86_64 | 1797937986260701209-0c1c1c0382b5 | 1797937986260701216-dab1de69df6b |

I checked all 240 posted CSV rows against the [worker design](https://github.com/Alex-Pennington/mARScom-modem/blob/cfe6fb9130ac96556e3358390fef26f396f9be6f/tests/wid0_integrity/pool_worker.py). Group main rows by mode, SNR, delay, power, lower edge, upper edge and offset. Drop x86 seeds 4900000–4900015, smoke and bridge. The other 16-case batches span cells. Sum stock/P/L transition columns within each architecture. The weak dual WEE counts were 62 and 46, EWW counts 1 and 0. No other transition changed L's delivery category. The combined stock exact / wrong / missing totals of 10,638 / 1,410 / 8,672 became 10,745 / 1,303 / 8,672 in 20,720 pairs. Net +107 or +0.516 percentage points, paired two-sided sign p = 2(1+109)/2^109 = 3.39e−31. Each target gained two exact single-path controls. All 864 strong controls kept their categories and all 192 nulls stayed missing. The loss maps to batch-0431, zero-based row 6 in the worker design. The failed attempt on batch-0399 covers different seeds.

The controller found 59 differing decodes and 32 outcome disagreements among 144 shared checks. Stock was exact only on ARM64 in 16 cases and only on x86 in 11. L produced the same one gain relative to stock on both builds. No audio hashes were recorded. The [frozen gate](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md) requires zero exact losses, zero newly wrong deliveries and resolution of bridge disagreements. The loss alone decides the result.

The controller retained the private exports. On receipt verify the source, bundle and worker hashes, requeue chain, carried receipts and fresh smoke. Compare the sorted task digests to #39, run pool_gate.py ARM_EXPORT X86_EXPORT and payload_audit.py, and inspect every bridge difference before interpretation. Task-level outcomes, acquisition, identification, payload damage, cost and lineage remain independently unverified.

## Test 1 · same seed, different waveform

The pinned [channel generator](https://github.com/Alex-Pennington/mARScom-modem/blob/cfe6fb9130ac96556e3358390fef26f396f9be6f/third_party/m110-modem/src/channel/appe_channel.h#L74) constructs a complex normal with `cd(normal(), normal())`. Each call consumes state. C++17 leaves the order of the arguments unspecified. Swapping the draws maps the gain z to i times its conjugate for these real filter coefficients and zero Doppler shift. The distribution can agree while the actual fade changes.

[order523.py](order523.py) uses the native expression and both explicit orders. For ARM seed 4806902 the worker design gives −3 dB, equal power, delay 2 ms, filter 450–2550 Hz, +75 Hz, +20 ppm and P before stock. Both arms acquired, identified WID 0 and reported EOM at bit 136. Both decoded five blocks. The local native expression and imaginary-first order both produced waveform SHA-256 prefix `4064ae8501f50b2b` and two exact deliveries. Real-first produced `5fd58910a490ec98`, one stock repair and one veto by P, reproducing the reported 17-error loss under L. Replaying either byte stream while changing the generator setting reproduced all recorded decisions and edit scores. This is a single-host intervention. The pool binaries' actual argument order remains to be verified.

[Control selection](control523.py) used published counts to select two separate eight-seed cells before local evaluation. Compare full stock/P/L categories. The +8 dB ARM cell at 0.5 ms, 0 dB relative, 300–2700 Hz and −75 Hz yielded six exact, one wrong and one missing with real-first, matching #39. Imaginary-first yielded eight exact. The +8 dB x86 cell at 1 ms, equal power, 300–2350 Hz and +75 Hz yielded seven exact and one wrong in both orders. It could not discriminate. A follow-up used the +8 dB x86 cell with the most missing outcomes, 0.5 ms, equal power, 300–2350 Hz and −75 Hz. Imaginary-first gave the reported five exact and three missing. Real-first gave seven exact and one missing. These controls were selected after publication. They support the sequencing hypothesis without establishing the cause of each bridge discrepancy.

Six disjoint local controls used −3 dB, alternating offset signs, the target band and 2 ms equal-power delay when dual. Native x86 matched imaginary-first on all four signals. For 5230003 the two orders yielded 15 versus 16 wrong bits. On 5230004 and 5230005 both were exact. On 5230006 real-first produced a 21-error delivery and imaginary-first missed EOM. Both dual controls reproduced the same results on identical audio under the opposite generator setting. Nulls 5230001 and 5230002 had identical audio within each seed and no delivery. Sample routing alone can change outcome labels. Any future cross-build study should sequence the draws explicitly, hash post-filter input audio and compare byte-identical inputs before attributing differences to the decoder.

## Test 2 · why P vetoed the exact stock repair

[lag523.py](lag523.py) held the real-first seed 4806902 waveform, lock, candidate pair, 20-sample guard contribution and frame coordinates fixed. Stock corrected all 17 errors in zero-based block 2. P retained the refined word at signed delay −20 samples. Its held-out score difference (stock proposal minus refined) depends on both the common timing and the relative spacing. The injected delay rounds to 19 samples at 9600 Hz. The sign specifies the other path relative to the tracked finger.

| Template delay | Timing −1 | Center | Timing +1 |
|---|---:|---:|---:|
| −21 | −0.015870 | −0.007541 | +0.001772 |
| −20 | −0.011060 | −0.002368 | +0.006109 |
| −19 | −0.005294 | +0.002737 | +0.009342 |

At center, moving just the **training** template to −19 left the decision wrong at −0.001764. Moving just the **evaluation** template to −19 flipped it at +0.001206. Moving both yielded +0.002737. Both words attained their best fitted and held-out scores at center and −19. Only 18 of 40 interval differences favored the repair at either matched spacing. The magnitude of evidence changed the sum. During development a reused template buffer accumulated prior values. The retained code clears every buffer on refill, checks the unshifted fit and prediction against the original scores and checks all 18 held-out scores by direct complex least squares within 1e−11. All figures above use the corrected reconstruction.

[agree523.py](agree523.py) tests a restricted exception to P's veto. For both words require unique maxima for both scores at the same center timing and same adjacent delay, and a positive held-out advantage there. Use the adjusted P output only when the two endpoint decisions agree. No injected parameter enters the selector. This restores the target. Neither 4700083, 4700096, 4701004 nor the five [partial regressions](payload-audit.md) triggered it. The five remain regressions versus stock. No promotion.

- Frozen before fresh evaluation at 45eec69e78c0650d365bfdde7cff7789c3d61ad2. On seeds 5230101–5230112 all arms were identical. Four dual bursts yielded two exact and two missing, four single-path controls yielded three exact and one missing, and four nulls gave no delivery. Zero proposed overwrites means zero opportunities to verify the exception.
- [Eight independent noise draws](conditional523.py) 5230201–5230208 on the original payload and fade were all exact without recovery. The original noise replay recovered the same audio hash and 17-error transition.
- [Local perturbations](rotation523.py) mix the original noise with each of three disjoint Gaussian directions 5230301–5230303 using coefficients sqrt(0.99) and ±0.1 before filtering. All six retained the same rejected 17-bit repair. All six exception decisions restored exact delivery, with adjusted margins +0.002018 to +0.003522. These correlated observations measure local sensitivity only. No independent activated gain has been shown.

### Can the known preamble choose the spacing?

[preamble523.py](preamble523.py) independently measures the primary and secondary maxima of the receiver’s mean fixed-preamble correlation profile. Refine both peaks by fitting parabolas through their nearest three samples and subtract their locations. Check the mean against the accepted frame profiles. On 4806902 the peaks were +0.0239 and −19.5620. Separation −19.5858 rounds back to −20. Only one of three frames had both local maxima at the searched positions. Of nine diagnostic bursts only the single-path 4701004 changed integer lag, from −20 to −19.

[fraction523.py](fraction523.py) linearly interpolates the adjacent template banks at the displayed fractional spacing while keeping the decision pair, timing and guard fixed. The 4806902 margin rose from −0.002368 to −0.000184 and still rejected the repair. The same operation at −19.4700 on 4701004 changed −0.003559 to +0.000261, favoring its known 22-bit block repair. That burst had no physical second path in the simulation and both outputs missed EOM. Reject peak interpolation alone as the solution. A favorable fitted delay need not identify a real tap.

## Test 3 · does the scoring noise also select the strongest rivals?

[Fixed-lock overlay](lock523.py) and [crossed lists](cross523.py) follow [the prior waveform test](fold522-results.md). Use 5202481 / 5201303 / 5203004, single path +4 dB, block 5, and noise 5220001–5220006 on the same tracked signal. Use stream 1 at the original variance. The original trace bytes, 2,496 sample positions, both soft vectors and merged list reproduce. Recompute the two passes at fixed phase, timing, compensation and masks. The pre-update and post-update masks differ at two entries. The measurement from each draw stays fixed as list sources change. The original list for that observation fixes the ridge penalty, and all comparisons use the original neighbor timing predictions. A separate simulation reference measures rank but cannot win unless the list contains it.

The correct word entered **one of seven** natural unions, through the refined pass of 5220003. For 5220002 it was absent yet would have beaten every candidate from all seven lists at both timings. Other draws alone repaired 5220002 but lost 5220003. Including all lists yielded two exact blocks, up from one, with five still wrong. The original 5203004 stayed at 24 errors.

| Observation | Own rivals above truth, midpoint / previous | Mean other-list count, matched size, midpoint / previous |
|---|---:|---:|
| 5203004 | 349 / 330 | 8.49 / 8.82 |
| 5220001 | 48 / 33 | 1.83 / 1.49 |
| 5220002 | 0 / 0 | 0 / 0 |
| 5220003 | 0 / 0 | 0 / 0 |
| 5220004 | 159 / 152 | 2.32 / 2.32 |
| 5220005 | 77 / 97 | 0.17 / 0.50 |
| 5220006 | 130 / 184 | 3.65 / 4.98 |

The table gives raw own counts. After scaling **each** list to the expected count for a uniform sample of 3,056 wrong candidates, the own list still had more rivals than every other list on five draws at both timings. The other two were ties at zero. Repeating this comparison for constraints {27,38}, {29,38}, {15,28,38} and {23,28,38} gave 5, 5, 4 and 5 strict own-list excesses at midpoint and 5, 5, 5 and 5 at previous timing. The constraint-specific equalization uses the minimum wrong-list size in each family. Oracle constraints are diagnostic only. Same-noise selection concentrates strong wrong rivals on this one fade. A second draw is unavailable to a normal receiver, so donor lists cannot serve as a fix.

## Reproduction and decision

Use [source cfe6fb9](https://github.com/Alex-Pennington/mARScom-modem/tree/cfe6fb9130ac96556e3358390fef26f396f9be6f) with the scripts in this directory through e64cd45e854b981ddbc3d4c7e0b9bfb38e375862. Local Linux x86_64, Python 3.12.16, NumPy 2.3.5, g++ 14.2.0, C++17 -O2 -ffp-contract=off, static linking on endpoint probes, factor 2. The 13 unmodified channel and modem headers matched the pinned Git blobs. Regenerating the transformed Walsh header and bench from the pinned source reproduced their bytes. No local ARM executable was run. Keep local synthetic traces and exports private. The endpoint simulator uses WID 0 SHORT, three preamble frames, 9600 Hz, 0.5 Hz two-sigma Gaussian fading, 3000 Hz SNR bandwidth before the eighth-order filter, and paired ±75 Hz / ±20 ppm offsets.

Use private scratch outside Git. Set PYTHONPATH to the absolute research tests/wid0_integrity directory and SOURCE to the source checkout. Skip initial generation if the existing predictive fixtures match. For the final two scripts use the existing private native516, trace515 and noise518 setup from [522](fold522-results.md). Start with new diagnostic subdirectories. The initial control script lacked a Path import and failed before running a control. Use f4ae626042e8e275b17e271037af6166b57e70be or later.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
python3 -c 'import generate,predictive_panel,os,pathlib; generate.build(pathlib.Path(os.environ["SOURCE"])); predictive_panel.build()'
python3 "$PYTHONPATH/order523.py"
python3 "$PYTHONPATH/control523.py"
python3 - <<'PY'
import control523
control523.controls=[('x86_64',[8,-75,-20,0.5,0,300,2350,'dual'],dict(EEE=5,MMM=3))]
control523.audit()
PY
python3 "$PYTHONPATH/lag523.py"
python3 "$PYTHONPATH/agree523.py" screen
python3 "$PYTHONPATH/agree523.py" fresh
python3 "$PYTHONPATH/conditional523.py"
python3 "$PYTHONPATH/rotation523.py"
python3 "$PYTHONPATH/preamble523.py" > preamble523.private
python3 "$PYTHONPATH/fraction523.py" < preamble523.private
python3 "$PYTHONPATH/lock523.py"
python3 "$PYTHONPATH/cross523.py"
```

SHA-256

```text
385c5d72292da191ccc039ae11b0153807345f14be8a2578bfbbdf72b868e7fe  preamble523.py
a46060f4f01bcb0ab46a88b85e618cef3def20fd87e1e783edf843156686d121  fraction523.py
a7d0a99b949b8a01e76a60bf81f312b094090ce1c27194cf1ce0cc7da9225f5c  agree523.py
f8b1ccfff39bf51da6e56db34ab5cad2695f23869d92b48368eb9d6e7ef6a7e2  conditional523.py
4d6781c1f7b74be5a9ff2c88da9f2522a26012960e3bb9a01fb4ad598cad9859  control523.py
95801d9f7f35cbfec0665c82c610aad45bf5c83bbf8313a7084daae0684d6bac  cross523.py
a737258bc6f8781152810c2628c18652cbf20c343d102fa228a4c3864d4ae1d4  lag523.py
81013d46074e30fabb9562ef3138db22665d2ba6d2a132a39f7c9f67d8cc09de  lock523.py
43f6689c90e81a04099f73df8017a55b1bcc07cafe34187a23face672ba14ce4  order523.py
295cb1021247d0e92439e46023575bc87a102c1267051d11dcb08544660a2a83  rotation523.py
70ca17f0f4f0a3919ee88055ce238a2779b331a821bea2838fea07845d6ff935  predictive/bench.cpp
ceaa88dfb7c7e31d6e1f8cc5d24c5251aa2c0510d6398ef64ad1f45452517f66  predictive/m110d/appd_walsh.h
98a4fe56f275e595e0b83dc0b81ffa74a1a93900638c587db5a6a4ecb8aa79dc  predictive/channel/appe_channel.h
```

## Next experiment

When private exports arrive, verify their digests against #39 and trace ARM64 batch-0431 row 6, the 18 carried x86 tasks and ARM64 batch-0399. For each shared mismatch compare the first divergent decoded field. Until then, use the pinned 4806902 real-first replay and archived harmful overrides. Test whether a direct fit to the known preamble waveform can separate timing bias from interference between overlapping peaks. On the same accepted frames, jointly fit two complex gains at each quarter-sample spacing within one sample of the measured delay. Eliminate the common timing offset on a fixed grid. Choose the spacing using held-out preamble chips only. Compare with integer, parabolic and four-score decisions on 4806902, 4701004, 4700083, 4700096 and the five partial regressions. Retain single-path controls to detect spurious secondary fits. Preserve every beneficial veto. Require activated independent paired gains without exact loss, newly wrong delivery, worsened block or null acceptance before advancing. For 5220002 isolate why the refined list omits the top-scoring reference by comparing its true-state rank and first differing survivor with 5220003. Keep labels diagnostic. Reserve large panels for Sindri.

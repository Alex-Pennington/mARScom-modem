# WID 0 SHORT · distinguishing the receiver clock from a timing selection error

December 23, 2026. Keep factor 2. A three-way timing check and new closed-path search recovered one additional exact message on fresh synthetic inputs. Only one fresh case triggered it. No evidence yet that new paths were necessary. The remaining 26-error case defeated even a search using the gain fitted to the clean reference.

## Did lock movement explain the earlier three-sample swing?

[Paired traces](timing514.py) on payload 5136108, fade 5135113, +3 dB single path, three preamble frames. Each instrumented run matched the prior native probe's header, counters and bytes with no shadow decoding. Both EOMs were 360. Block 8 observed and clean samples matched [the saved grids](cross513-results.md) within 1e−10. The first samples below include the 34-sample guard. Sample units are at 9600 Hz. Timing corrections and residual carrier in radians per chip are at block entry, in order 7 / 8 / 9.

| Noise | Estimated carrier Hz | Clock ppm | Timing correction | Residual carrier | First sample |
|---|---:|---:|---|---|---|
|5137003|−74.724981|−62.564|1.459 / 2.222 / 2.453|−0.002040 / −0.004455 / 0.001209|44709.964 / 49830.407 / 54950.317|
|5138004|−74.717794|+4.586|−1.032 / −0.684 / −0.876|−0.000802 / −0.001815 / 0.000423|44710.174 / 49830.545 / 54950.377|

[Crossed timing](cross514.py). A positive template advance k places the signal origin at sample t minus k. Transfer between locks by adding target t minus source t to source k. Guarded Walsh projections chose 0.5 / 1 / 0 and 1 / −2 / 1.5. For the causal predictor, advance the previous fitted origin by 5120 samples. For the midpoint, average the two neighboring fitted origins. Leave each central observation and list untouched. Use the three-mode raw fit with the same penalty formula. Score truth separately, excluding any identical word from the count ahead. Clean percentages are least-squares residual energy over clean energy. The oracle row minimizes this residual over ±3 in 1/32 steps and has no role in selection.

| Timing | 5137003 advance | Clean % | Wrong ahead | 5138004 advance | Clean % | Wrong ahead |
|---|---:|---:|---:|---:|---:|---:|
|Blind|1|1.535|0|−2|89.171|1828|
|Other lock|−2.139|89.138|571|1.139|1.577|20|
|Previous|0.943|2.051|0|1.372|0.480|13|
|Midpoint|0.516|8.817|0|1.520|0.647|10|
|Clean oracle|1.281|0.449|0|1.406|0.458|13|

The sample positions differed by 0.138752 and the clean fitted origins by 0.013752 sample. Reject a three-sample displacement of the received grid. The blind maximum on 5138004 hit the negative boundary despite a 2.73% relative lead over the runner-up. Neighboring timing corrected much of the mismatch but still selected an 18-error word. Truth was absent from all 3,067 original proposals. Even perfect coverage would leave a ranking problem.

## Does shared gain or a new search recover the word?

[Common gain](common514.py) projects each noisy Walsh interior onto the mean of four templates, then smooths the 120 complex estimates across three blocks with a Gaussian kernel of 0.5 Hz standard deviation and unit diagonal loading. This extends the assumed bandwidth to allow residual carrier. No decisions or reference symbols are needed. At midpoint timing on 5138004, normalized squared deviation from a three-mode clean reference gain was 0.21042. Four old candidates beat truth with shared gain, one with clean gain. On 5137003 deviation was 0.04747 and both ranked truth first.

[New search](list514.py) uses max-log bit differences, increment 11, both K=7 generators, eight best closed paths per start state and whole-waveform rescoring of the 512 proposals. Verify trellis scores by re-encoding, check the reference against the native dibits and keep it outside the search. Whitening uses the prior 5120001–8 lag-12 fit with loading 0.001. Results on 5138004 follow.

| Gain | Weight | Nearest errors | Trellis winner errors | Rescored errors | Ahead of truth inside new list |
|---|---|---:|---:|---:|---:|
|Common|Raw|5|20|27|Absent|
|Common|Whitened|3|18|27|Absent|
|Clean diagnostic|Raw|0|18|22|13|
|Clean diagnostic|Whitened|0|20|22|3|

On 5137003 all four trellis winners had nine errors and all rescored winners were exact. Reject unconditional replacement because it increased 26 errors to 27 on 5138004. [Fixed-rival calculation](explain514.py) held each clean-gain search and winning rival fixed, then added the measured synthetic noise back to the clean samples. Each rival overtook truth at 93.88% raw or 90.01% whitened noise amplitude. Direct residual differences matched the scoring calculation within 1e−9. This is a conditional diagnostic on selected rivals, not a probability or a bound on decoder performance.

## Disjoint check at fixed stock endpoint

[Guard frozen at 310184c](https://github.com/Alex-Pennington/mARScom-modem/commit/310184c9930a33b53d261d8a3a694008f563924e). For stock EOM 360 and complete 360-bit output, require a nonweak block 8 with first/refined disagreement. Keep stock if the range of blind, previous and midpoint advances exceeds one sample. Otherwise require the same unique raw waveform winner in three separately generated lists using common gain. Change only block 8 offline. The midpoint uses the following block, so this is a buffered decision. On calibration 5137003 was repaired and 5138004 vetoed. Clean samples, labels and reference rows do not enter the guard.

Choose four of 128 new simulated magnitude profiles closest to 5135113 over block 8 before decoding. [Replication frozen at 68c7969](https://github.com/Alex-Pennington/mARScom-modem/commit/68c79696887ff32e38dc4db2795b3e87c8543803) used the same rule with a separate set near 5141021 after the first result. Each triple gives payload, fade and signal noise. Each has a filtered null using the payload seed on noise stream 1, with no signal. Both runs use +3 dB singles and corresponding noise power. Each baseline and edit use the same observation. No null or missing message can create a new delivery in this replay.

| Group | Payload / fade / noise | Stock exact / wrong / missing, signals | Guard | Null accepts | Stock CPU including nulls |
|---|---|---|---|---:|---:|
|First|5142033 / 5141013 / 5143001, 5142094 / 5141021 / 5143002, 5142148 / 5141113 / 5143003, 5142172 / 5141104 / 5143004|2 / 1 / 1|3 / 0 / 1|0 of 4|9.589 s|
|Replication|5145045 / 5144015 / 5146001, 5145075 / 5144017 / 5146002, 5145088 / 5144071 / 5146003, 5145195 / 5144029 / 5146004|1 / 0 / 3|1 / 0 / 3|0 of 4|8.864 s|

One fresh edit, 23 errors to exact on 5143002. No observed loss, increased errors or new wrong. Two-sided paired sign p=1 on one discordance. No exposure on a fresh exact message or in the replication. The triggered native trace cost 0.906 s CPU in a separate pass and Python selection 0.448 s thread CPU. These are diagnostic costs. RSS and production overhead remain unqualified.

[Attribution](explain514.py). Both previous endpoint arms retained the 23 errors. The short voter hit a raw veto and the alternate-lost voter never ran. Yet the original 3,062-word list contained truth. Advances 1, 1.06939 and 1.04179 each ranked it first under both raw per-path and common gain scoring. The new lists also ranked it first after rescoring a 27-error trellis winner. No evidence that expansion was necessary for this gain.

[Three full-list timing votes](sides514.py) at the blind center and ±0.5 kept all eight cached exact blocks and repaired both 5137003 and 5143002. They unanimously chose the same 22-error word on 5138004. These were selected block controls, not fresh endpoint tests. Reject using local unanimity as proof of correctness. Retain the independent neighboring timing check for investigation.

## Reproduce and continue

Base fb19ae3ad854dcef80ec6e8c5784075067e3e1a1 through 13e9be303e1a011c8962cf4d61dd3e9d884b80dc. Use the [prior private scratch setup](cross513-results.md) with auditshift510, bypass513, grid510, null512, replay512 and stable513. Linux x86_64 GCC 14.2.0 C++17 -O2, Python 3.12.16, NumPy 2.3.5, assertions on. Synthetic −75 Hz, −20 ppm, 0.5 Hz two-sigma Gaussian fading, 300–2700 Hz eighth-order edges, SNR referenced to 3000 Hz before filtering. Assume the known synthetic filter and offset. Use a fresh output directory for new captures. Keep private grids outside Git and reuse available caches.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in timing514 cross514 common514 list514 guard514 hold514 explain514 sides514
do
    python3 "$PYTHONPATH/$name.py"
done
python3 -c 'from short513 import panel;from stable513 import panel as other;t=[(5142094,5141021,5143002,"single",3)];panel(t);other(t)'
```

**Next test.** Reuse timing514/private and the original grids. Compare three-way raw per-path scoring on the existing list to the frozen common-gain search on 5137003, 5138004 and 5143002. With the same timing veto, measure the minimum score gap, CPU and exact agreement. Check the earlier harmful 4790011 and 4793197 overrides on their actual affected blocks, adapting the trace indices and keeping EOM fixed. Require exposed correct controls before inferring safety. Reject any new wrong, loss, increase in errors or null acceptance. Keep the 5138004 veto. Its unresolved question is whether the winning rival differs mainly in low-energy bins or exploits correlated noise elsewhere. Compare its template difference energy with the signed noise projection by Walsh bin at fixed gain. No new large panel.

[Issue #39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39) has no posted endpoint receipts or accessible private exports at this check. Prioritize pool_gate.py once both verified exports arrive. The earlier #34 controller summary concerns separate jobs.

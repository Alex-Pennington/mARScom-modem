# WID 0 SHORT · Why a two-bit error passed confirmation

December 23, 2026. Local synthetic diagnostic only. Keep factor 2 and the existing checksum gate. The [previous rejected count retry](lock479-results.md) is reproduced only in scratch. Both payloads are 45 bytes. Stock missed all four messages. The unguarded retry ended all four at bit 360. Only block 6 was wrong in the two failures.

## Fixed candidates and timing

[map479.py](map479.py) fixes noisy synchronization, direct path, word lists and block sampling. Compare the incoming refined word with truth on errors. On exact controls the rival is the strongest noisy one- or two-bit neighbor, held fixed across interventions. Positive gaps favor the rival. Each entry is the reduction in squared residual divided by the original received energy, using the same four-symbol training radius and held-out symbol plus guard. Removing noise retains the fade, audio filtering and carrier correction. The two partial interventions independently replace observations used in training or in scoring. They are offline sensitivity tests.

| Payload | Noise | Errors | Original gap | Clean training only | Clean scoring only | Both clean |
|---|---|---:|---:|---:|---:|---:|
|4795418|4795009|2|+0.010913|−0.000206|−0.022006|−0.019798|
|4795418|4795012|0|−0.006282|−0.010308|−0.017485|−0.016392|
|4795538|4795009|17|−0.007342|−0.012158|−0.028570|−0.024825|
|4795538|4795012|0|−0.014005|−0.016828|−0.023832|−0.023694|

On 4795418 noise 4795009, the two-bit error beat all 40 single flips and 780 double flips, including truth. Two other neighbors also beat truth. The best neighbor had four errors. Without additive noise only truth beat the incoming word. On 4795538 the incoming 17-error word lost to truth even under noise, yet none of its neighbors beat it. The word was outside correction range. In the original first/refined union 96 and 14 words respectively beat truth, falling to zero on both clean grids. Neither exact control lost to any neighbor or union member on either grid. A local maximum does not certify integrity.

## Which symbols mattered?

Zero-based Walsh symbols, fade 4791001. The 40 scoring bins have 47, then 38 × 64, then 17 samples. We measured mean simulated path power at rounded sampling positions, separately from residuals. The weakest ten bins were 12–21 on all four grids. Minimum power was about 0.0042 at 16. On the two-bit error, re-encoding changed dibits 1, 6, 9, 10, 17, 20, 21, 23, 25 and 28. Fitted gains also move residuals on unchanged symbols.

The weakest ten bins supplied only 16.7% of positive evidence favoring the two-bit rival. No four consecutive bins contributed a majority. The largest share was 40.3% at 26–29. Removing those signed contributions alone would still leave a gap of +0.005214. Symbol 28 alone contributed +0.003565 at power 0.104. Replacing observations by clean samples in each four-bin interval and refitting gains reversed the gap only at 25–28 (−0.002413), out of 37 overlapping interventions. The 17-error rival lost under all 37, as did the fixed rivals on both exact controls. This implicates noise affecting both fit and evaluation away from the deepest fade. Neither a persistent preference without noise nor concentration in a single weak interval explains the false confirmation. The interventions interact and their effects do not add.

## Can observed samples alone expose the error?

[omit479.py](omit479.py) removes each four-bin interval from both gain fitting and evaluation. Two edge-adjacent intervals leave one endpoint with no training and are excluded. The sufficient-statistic implementation checks every unmasked candidate score against the native residual loop within 1e−9. These are dependent perturbations, not independent trials.

| Payload / noise | Refined list defeats in 35 valid windows | Neighbor defeats in 35 | Refined rivals ahead under shared fit | Best shared rival minus incoming |
|---|---:|---:|---:|---:|
|4795418 / 4795009|7|0|1|+0.000445|
|4795418 / 4795012|4|0|0|−0.003742|
|4795538 / 4795009|35|11|119|+0.013847|
|4795538 / 4795012|0|0|0|−0.008607|

Reject an any-window veto. It discards a correct control, and the neighborhood alone misses the two-bit error. Do not tune a threshold on these counts.

[shared479.py](shared479.py) instead averages the four shaped direct templates at each Walsh position before fitting gain. The unknown signs cancel except on the chips common to all four waveforms. Pulse overlap and filter mismatch can still affect this estimate. Individual words retain their full templates for prediction. Only one refined rival outranks the false confirmation, and it has 15 errors. The two-bit word still beats truth by 0.013747. No one- or two-bit neighbor defeats the incoming word in any of the four cases. Test shared-fit disagreement as a veto only. Never substitute the rival.

## Does the extra veto transfer?

[checkshared479.py](checkshared479.py) preserves stock deliveries. Only on a missing endpoint and a changed proposal for WID 17, it reproduces the rejected retry. At every first/refined disagreement require a zero-delay shadow check and no refined challenger ahead of the incoming word under either gain fit. Missing checks fail closed. Compare on identical seeded audio.

| Group | Pairs | Stock E/W/M | Unguarded E/W/M | Candidate fit E/W/M | Both fits E/W/M |
|---|---:|---:|---:|---:|---:|
|Selected four|4|0/0/4|2/2/0|2/1/1|2/0/2|
|Four fresh payloads × two selected noises|8|0/0/8|5/3/0|5/0/3|5/0/3|
|Six fresh noises on 4796532|6|0/2/4|0/2/4|0/2/4|0/2/4|
|Disjoint single, dual, null|9|4/0/5|4/0/5|4/0/5|4/0/5|

E/W/M mean exact, wrong and missing. Fresh payloads 4796532, 4796600, 4796609 and 4796723 share the same fade and noise seeds as the selected cases, with burst-specific noise scaling. The three rejected wrong messages carried 20, 24 and 27 errors. Only the original selected two-bit mistake needed the extra veto. Noise 4798001–4798006 and independent groups 4798101–4798103 never exercised a retry. All three nulls were missing. There is no independent evidence for the added veto. Keep the retry disabled. No population inference from these small dependent screens.

## Two stock wrong deliveries

[stockshared479.py](stockshared479.py) verifies unchanged decoded bytes, endpoints and word traces. On 4796532 with fade 4791001 both fresh failures already passed WID 17 and reached EOM 360. On noise 4798002 and 4798004 respectively, block 6 quality was 0.314213 and 0.287651, alternate boundary won, and the first/refined words disagreed in 24 and 21 bits. Incoming errors were 18 and 17. Both first and refined lists contained truth. Direct radius-four rescoring ranked it first in both unions (2,846 and 2,916 unique words). Stock measured zero delay and bypassed recovery. This differs from the two-bit error where the correct word was absent and lost on score.

## Agreement before changing delivered bits

[defer479.py](defer479.py) leaves the stock decoder and count decision alone. Score a disagreement in shadow when quality is at least 0.25 and below 0.32, alternate boundary wins and measured delay is zero. Require identical nonstock winners from the first and refined lists under candidate-trained gains and the refined list under shared-template gains. Only replay the proposed bits for complete 40-bit payload blocks ending at or before the stock EOM, with valid identification and an exact byte-length match to that endpoint. Restore the six-bit rotation before comparing with the actual returned bytes. The two executions must agree byte-for-byte before replay. No feedback, EOM search changes or transmitted-bit decisions. This tests the effect of a deferred edit on the returned payload, not a deployable implementation.

- Both selected stock failures became exact at bit 360. The correct block 1 on 4798004 remained intact. Two selected exact controls stayed exact without an eligible change.
- [defercheck479.py](defercheck479.py) froze the rule for 19 more pairs. On payloads 4798224, 4798258 and 4798302 crossed with 4798002 and 4798004, five exact messages stayed exact. One 25-error delivery became exact (4798224, 4798004). On 4798302 with noise 4798004 the shared estimate alone would have introduced 20 errors in a correct block.
- On 4798224 with four fresh noises 4799601–4799604, one 26-error delivery became exact (4799601), one stayed exact and two stayed missing. Both additional repairs used fade 4791001. They do not constitute independent propagation evidence.
- On disjoint groups 4799701–4799703 there were two exact and seven missing, unchanged. All three noise-only inputs remained missing. No eligible full payload block was tested on these nine controls. Across the 19 pairs, two wrong-to-exact, eight exact-to-exact, nine missing-to-missing, no new wrongs or exact losses.
- Seven historical stress cases from [the direct comparison](direct479-results.md) all stayed wrong. At noise and fade 4790011 this prevented the previous 16 → 23 and 15 → 27 deteriorations on 4790011 and 4793197. The first vs refined candidate fits already disagreed on every one of these seven block-6 decisions. On 4793058 with fade 4791001 this also forfeited a 22 → 0 repair. The first, refined and shared proposals had 22, 0 and 23 errors. The incremental value of the shared fit remains unproven.

## Independent fade challenge and decision

[fadecheck479.py](fadecheck479.py) chose the four closest of 128 fresh simulated fading profiles by RMS difference from the magnitude of fade 4791001 at the 40 nominal block-6 symbol centers. Selection used no receiver outcomes. Each new 45-byte payload and independent fade/noise group was paired at −1 and +8 dB. This enriched diagnostic is conditional on fade geometry.

| Payload / fade / noise | −1 dB | +8 dB | Eligible full blocks at −1 dB |
|---|---|---|---|
|5101117 / 5100033 / 5102001|Exact unchanged|Exact unchanged|6, all correct|
|5101136 / 5100111 / 5102002|Wrong unchanged, 47 errors|Exact unchanged|0 and 6, no consensus|
|5101185 / 5100041 / 5102003|Missing unchanged|Exact unchanged|None delivered|
|5101270 / 5100026 / 5102004|Exact unchanged|Exact unchanged|None|

On 5101136, WID 17 and EOM 360 were valid. No other block had a bit error. Both blocks had zero measured delay and an alternate boundary win. Ground truth was scored separately after ranking.

| Block | Quality | Incoming errors | First / refined / shared winner errors | Closest first / refined distance | Union size | Above truth | Truth / best candidate score |
|---|---:|---:|---|---|---:|---:|---|
|0|0.2546863|25|16 / 4 / 3|10 / 3|3,070|0|0.046143 / 0.040824|
|6|0.2699867|22|22 / 23 / 19|8 / 2|3,047|52|0.061796 / 0.067458|

**Hold the deferred rule in research.** It corrected four selected or conditional examples on one fade. On independent fades there was no repair. Supplying truth to the fixed scorer would solve the search shortfall in block 0 but still lose in block 6. A missed correction and a destructive replacement have different consequences. Do not relax agreement to gain partial corrections. No change to stock, no new workload, no statistical or interoperability claim. Local diagnostic builds repeat substantial work, so their timing is unsuitable for deployment estimates.

**Next diagnostic.** Freeze both lists, timing and gains methodology on 5101136 / 5100111 / 5102002. For blocks 0 and 6 compare the top eight refined paths by candidate-trained score against the top eight by shared-template score. Deduplicate and test whether their disagreements span truth by enumerating all bitwise combinations between each pair differing in at most eight bits. Log cap exclusions, unique count, closest distance, truth rank, winner errors and CPU. Do not insert truth into the search. Compare the unchanged and expanded lists on the matched +8 dB control and the exact −1 dB block 6 control 5101117 / 5100033 / 5102001, forcing shadow scoring only where necessary. Separate list inclusion from actual ranking. If block 6 still fails with truth supplied offline, isolate training and scoring noise before considering any new rule. Require active independent controls and fresh validation before advancing.

## Reproduction

Base 2834b219d6222682ba2b4c560b1d80041c0af652 on sindri/dsp-research, scripts through 5055ca655c75340b1b1bd8f13bdbe5c7641c6eda. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16 with assertions. Synthetic SHORT WID 0, three preamble frames, 9600 samples/s, −75 Hz, −20 ppm, 300–2700 Hz filter, 0.5 Hz Gaussian Doppler, SNR referenced to 3000 Hz before filtering. Secondary tap when present at +0.5 ms and −6 dB relative power. Single path at −1 dB unless stated. No private pool exports available for independent analysis. Run in private empty scratch with SRC the absolute checkout root. Keep generated files and logs out of Git.

```sh
set -e
export PYTHONPATH="$SRC/tests/wid0_integrity"
python3 -c 'import generate,predictive_panel,one478,four479,cross479,union479,model479,lock479,header479,count479,confirm479,sys; generate.build(generate.P(sys.argv[1])); predictive_panel.build(); one478.build(); four479.build(); cross479.build(); union479.build(); model479.build(); lock479.build(); header479.build(); count479.build(); confirm479.build()' "$SRC"
for s in map479 omit479 shared479 checkshared479 stockshared479 defer479 defercheck479 fadecheck479
do
    python3 "$PYTHONPATH/$s.py" >"$s.private"
done
python3 - <<'PY'
from defer479 import test,ThreadPoolExecutor,json
cases=[(4790011,4790011),(4793197,4790011),(4793027,4790011),(4793058,4791001),(4793164,4790011),(4793164,4791001),(4793197,4791001)]
with ThreadPoolExecutor(3) as pool:
    for row in pool.map(test,[(s,f,4790011,'single',-1) for s,f in cases]):print(json.dumps(row),flush=True)
PY
FADE479=5100111 NOISE479=5102002 SHADOW479=1 defer479/probe 5101136 short -1 -75 -20 .5 -6 300 2700 single 0 2>&1 >/dev/null | grep -E '^(word |union |mode |read )'
```

In map479, near rows report clean flag, incoming errors, neighbor counts above truth and incoming, best neighbor errors, union count above truth, best neighbor and incoming gaps to truth. Term rows give condition, index, samples, path power, dibit difference and signed contribution. In omit479 each row gives list ID (0 refined, 1 neighbors), challengers, valid omissions, defeats, full gap, peak start, peak gap and peak winner distance from incoming. In shared479 each list reports number above incoming, best gap to incoming and best errors. Deferred rows give parameters, label pair, errors before and after, EOM, shadow calls and per-block change flag with errors for incoming, first, refined and shared.

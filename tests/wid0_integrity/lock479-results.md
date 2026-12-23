# WID 0 SHORT · Where four zero-block messages stopped

December 23, 2026. Six selected noise draws from [the noise study](noise479-results.md), same 45-byte payload 4793058 and fade 4791001. The exact control was 4794001 and the wrong control was 4794003. These are conditional synthetic diagnostics.

## Observed locks

All six first selected a nine-fixed lock at sample 1925 against the unfiltered synthetic start at 1920. Each fitted one frame, leaving clock correction at 0 ppm despite −20 ppm injected. The first count was parity-valid 2. The second and third fixed sections scored 0.228–0.296 and 0.163–0.217 after rounding, below the normal 0.35 gate. All reported nine-fixed final locks used one count. Expected raw WID 17 means waveform 0, short interleaver 1, K=7 and valid checksum.

| Noise | First fitted start | First Hz | First raw ID | Reported data start | First quality | Stock result |
|---|---:|---:|---:|---:|---:|---|
|4794001|1924.802|−74.512|17|8836.802|0.38188|Exact|
|4794002|1925.075|−74.702|49|8837.075|—|Checksum rejected|
|4794003|1924.692|−74.534|17|8836.692|0.39827|Wrong, 17 errors|
|4794005|1924.950|−74.825|16|8836.950|—|Checksum rejected|
|4794006|1924.962|−74.516|16|6789.578|0.16953|First block below 0.25|
|4794008|1924.904|−73.949|209|8836.904|—|Checksum rejected|

Raw 49 means waveform 0/interleaver 3, 16 means 0/1 and 209 means 3/1. All three imply K=7 and failed checksum. Data starts on rejected IDs are predictions only. On 4794006 the single-fixed retry at 2949.578, −76.268 Hz passed raw 17. The last of the nine fixed symbols is itself the single-fixed symbol. It is eight Walsh symbols (1024 samples) later, and the shorter frame extrapolates three intervals of 1280 instead of 2304 samples. The resulting start was 2047.383 samples early relative to the nine-fixed prediction. This explains how a valid header can still give no payload.

## Matched interventions

Replacing only the nine-fixed fitted start with 1924.802167684617 after clock fitting recovered none, preserving both controls and all four misses. Raw 209 became 208, still invalid. The single-fixed retry remained unchanged. Substituting only the control frequency recovered 4794008 exactly but exposed 23 errors on 4794002. A normalized noncoherent three-frame vote on predicted positions after count 2 added no correct header. It produced 49, 16, 48 and 145 on the four misses. Reject these alternatives.

Supplying raw 17 only on the initial nine-fixed count-2 read let all four reach EOM 360. Two were exact (4794005 and 4794008). The others contained 23 and 20 bit errors (4794002 and 4794006). This offline intervention measures exposure, not a receiver rule. A correct header alone cannot ensure an intact payload.

## Can a locally measured phase recover the header?

For a single accepted nine-fixed frame with count 2, reconstruct the parity-valid count and use its 128 chips to estimate phase immediately before the identifier. For a stock miss only, retry if the ordinary checksum failed and the new hard decision is valid WID 0 SHORT K=7 (17). This is a narrow diagnostic for the three-frame fixture. No changes to other waveform defaults. The known-header override is disabled here.

- Selected four misses. Only 4794008 changed, from missing to exact. Its estimated phase shifted −0.577 rad. All three other misses stayed missing.
- Twelve fresh noise draws 4795001–4795012 on the same payload and fade at −1 dB. Stock exact/wrong/missing was 3/3/6. Retry gave 3/5/4. Draws 4795009 and 4795012 exposed 18 and 23 incorrect bits respectively, all in block 6 with EOM at 360. Reject the unguarded retry.
- Independent seeds 4795101–4795104 at −3 dB, each single, dual and null. Three exact, five missing signals, four nulls without EOM across both arms. No changes. A re-read on dual 4795101 still stopped without EOM.

On both new wrongs and the exact rescue, each 1,536-path list contained the correct word. The four-symbol direct fit ranked it first on all three in shadow. The two errors spanned the existing 0.32 threshold (0.329064 and 0.309244). Both won the alternate boundary and measured zero delay. A linear slope would still give 19 errors on 4795009. Rejecting every first/refined disagreement would also discard the exact rescue, which disagreed in blocks 0, 1 and 6.

## Confirmation without replacing bits

For newly exposed endpoints only, veto if any first-pass versus final disagreement lacks a zero-delay direct refined-list check that selects the existing final word. Include the marker block. This rule never rewrites payload bits. It cannot detect an error shared by both passes. Its missing-only restriction preserves delivered stock outcomes by construction.

On the three selected changes, confirmation retained the exact repair (three of three disagreements confirmed), vetoed both wrongs (one of two confirmed on each) and left their stock status missing. On a second set of 12 fresh noise draws 4795201–4795212 the result changed from 5 exact, 4 wrong, 3 missing to 6 exact, 4 wrong, 2 missing. Only 4795206 changed, with its one disagreement confirmed. No fresh wrong proposal challenged the veto on this set. On independent 4795301–4795304, two exact and six missing signals were unchanged, and no null accepted. None triggered a retry. This is insufficient independent evidence of benefit or safety.

## Decisive counterexample and handoff

Crossing the four changed noise seeds with disjoint 45-byte payloads 4795418 and 4795538 on fade 4791001 gave eight stock misses. Unguarded retry gave 5 exact, 2 wrong and 1 missing. Confirmation gave **5 exact, 1 wrong and 2 missing**. Reject both retries. The four noise draws were selected for changes. Do not pool these cases with the fresh screen or estimate a population gain.

At 4795009 both new payloads read 18 → 17 and reached bit 360. Both had disagreements in blocks 1 and 6. Both block 1 words were correct. For 4795418, block 6 quality was 0.308195, alternate won, delay was zero, and both disagreement checks passed. The final word still had two errors. The nearest first and refined paths were seven and two bits from truth. Even when scored separately, truth lost to 96 union entries by up to 0.010913. For 4795538 the 17-error block failed confirmation. Its refined list included truth, but 14 entries beat it. Successful confirmation can be a shared decoder error even on a checked disagreement.

**Next test.** Keep the retry disabled. On block 6 of these two inputs and the two exact 4795012 controls, map transmitted versus chosen coded dibit differences onto the local fade and per-symbol residuals. Use one- and two-bit neighbors of the incoming word to test whether the observed gap comes from a short interval of poor channel evidence or persistent preference across the block. Freeze the same candidates and timing, remove only additive noise, and compare sign and concentration of the gap. No truth-assisted receiver decisions. Require a disjoint challenge for any viable rule. Prioritize verified private pool exports on arrival.

## Reproduction

Base 1a8c0bfdf0fc823c197aefe8faca8f68ae12a870, scripts through e9cd715873c9c1cdbd974dd5ff7fdeee0debc27e. Linux x86_64, Python 3.12.16 assertions enabled, GCC 14.2.0 C++17 -O2. Offline WID 0 SHORT, three preamble frames, 9600 samples/s, 300–2700 Hz, −75 Hz and −20 ppm. Gaussian Doppler 0.5 Hz. Selected single-path −1 dB, disjoint controls −3 dB, SNR referenced to 3000 Hz. Dual secondary +0.5 ms at −6 dB. Same noise seed means the same standard-normal sequence, with power scaled per burst. Keep logs private. In empty scratch with SRC the absolute checkout root run

```sh
export PYTHONPATH="$SRC/tests/wid0_integrity"
python3 -c 'import generate,predictive_panel,one478,four479,cross479,union479,model479,sys; generate.build(generate.P(sys.argv[1])); predictive_panel.build(); one478.build(); four479.build(); cross479.build(); union479.build(); model479.build()' "$SRC"
for script in lock479 header479 count479 countcheck479 expose479 confirm479 crosscount479
do
    python3 "$PYTHONPATH/$script.py" || exit 1
done
python3 -c "from lock479 import run
for s in (4795418,4795538):
 r=run(4795009,{'COUNT479':'1','SHADOW479':'1'},'confirm479/probe',s,4791001)
 print(r[:5],[l for l in r[-1] if l.startswith(('read ','word ','confirm ','union ','phase '))])"
```

E/W/M denote exact, wrong, missing. Triples give stock, retry, confirmed. The first and second sets of independent controls used distinct seeds. Neither set demonstrates a null acceptance bound. All receiver instrumentation lives in scratch. No production change or pool submission.

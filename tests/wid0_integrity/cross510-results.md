# WID 0 SHORT · Separating missing candidates from score errors

December 23, 2026. Offline single-path diagnostics from [the two-block failure](map479-results.md). The original 45-byte payload 5101136 with fade 5100111 and noise 5102002 at −1 dB ended at bit 360 with 25 errors in block 0 and 22 in block 6. Its matched +8 dB control was exact. A second exact control used 5101117, fade 5100033 and noise 5102001 at −1 dB. All timings are fixed within each burst. Each shadow run checks stock identification, endpoint, bytes and block traces against the same input without shadow scoring. No proposed edits feed the receiver.

## Recombination test

[cross510.py](cross510.py) takes the top eight distinct refined paths under each of two scoring methods. The first fits gains to each candidate and the second fits the mean of the four shaped Walsh templates. Both exclude the target symbol and guard. For every cross-pair with at most eight differing bits, enumerate all subsets of these differences. Deduplicate and append to the original first/refined union including the unchanged word. Rank by candidate-trained radius-four held-out score. A separate comparison adds all one- and two-bit flips around each method's single leading refined path to the original union. Transmitted bits are used only in the subsequent audit.

| Input / block | Original size | Pairs excluded of 64 | Unique generated | Expanded size | Nearest errors before → after | Words above truth before → after | Winner errors before → after |
|---|---:|---:|---:|---:|---|---|---|
|−1 dB / 0|3,070|56|36|3,100|3 → 1|0 → 0|4 → 4|
|−1 dB / 6|3,047|59|67|3,109|2 → 2|52 → 53|23 → 23|
|+8 dB / 0|2,341|54|107|2,435|0 → 0|0 → 0|0 → 0|
|+8 dB / 6|2,294|58|36|2,324|0 → 0|0 → 0|0 → 0|
|5101117 / 6|2,977|59|67|3,039|0 → 0|0 → 0|0 → 0|

Neither search produced the missing words. The flip comparison reached 4,710 and 4,687 words on the failures with nearest distances one and two. All five winners stayed unchanged. Reject both as standalone repairs. On the two failures, generating and scoring the original lists cost 1,036 and 948 ms thread CPU. Sorting and shared ranking added 121 and 137 ms, recombination and incremental scoring added 7 and 16 ms, and the separate flip comparison took 393 and 446 ms with cached scores. These are single instrumented measurements. They exclude initial template and shared-gain setup.

## Noise isolation on the original union

Use the same simulator realization before additive noise, preserving filtering, sample indices and noisy synchronization. Replace gain-training observations, held-out evaluation observations or both. Keep the denominator fixed at original noisy energy. Each cell gives the number of incorrect words ahead of the separately evaluated reference and the best incorrect score minus the reference score.

| Block | Original | Clean training | Clean evaluation | Both clean |
|---|---:|---:|---:|---:|
|0|0 / −0.005319|0 / −0.003296|0 / −0.011045|0 / −0.010925|
|6|52 / +0.005662|0 / −0.002612|0 / −0.002913|0 / −0.003661|

The noisy replay matched each original score to 1e−10. For block 6 either intervention alone reverses the ranking, with the threshold crossed only when both uses of the observations include noise. This diagnostic depends on unavailable clean observations. Neither intervention adds a path to the decoder.

## One further bit and a smoother gain estimate

[slope510.py](slope510.py) flips each of 40 bits once around every generated word, then takes the union with the original and recombined lists. It scores the same words with the original radius-four constant gain and a complex linear gain fitted by weighted least squares within 12 symbols on either side. The latter uses weights 1 − |t|/12.5 at sample distance t in symbols, excluding the held-out symbol and the same guard. Both methods evaluate against the unchanged noisy samples.

| Input / block | Final size | Nearest errors | Constant / linear winner errors | Incorrect words ahead, constant / linear | Extra flip CPU / linear scoring CPU (ms) |
|---|---:|---:|---|---|---|
|−1 dB / 0|4,380|0|0 / 0|0 / 0|392 / 3,847|
|−1 dB / 6|5,405|2|23 / 13|53 / 3|593 / 4,123|
|+8 dB / 0|6,065|0|0 / 0|0 / 0|1,170 / 4,833|
|+8 dB / 6|3,603|0|0 / 0|0 / 0|416 / 2,920|
|5101117 / 6|5,333|0|0 / 0|0 / 0|363 / 2,500|

Block 0 became exact under both fits, by 0.005319 and 0.004050 over the nearest competing scores. For block 6 the best linear rival still beat the separately scored reference by 0.002038. The linear fit changes radius, taper and slope together, so the relative contribution of each is unknown. None of the three control blocks regressed. The linear pass here scores every final word even when the original winner was already present.

## Paired replay decision

[novel510.py](novel510.py) checks only first/refined disagreements on nonweak blocks below 0.32 with alternate boundary win and zero measured delay. The radius-four winner must be unique and absent from the original union. Only then run the linear fit and require the same unique winner. Replay only complete payload blocks after valid stock identification and EOM with consistent byte length. Verify unchanged stock bytes before replay. No count retry.

- The target went from 47 errors to 22 at EOM 360. This is still wrong. Block 0 was corrected. Block 6 retained its 22 errors instead of taking a 23-error winner. Two historical destructive cases on fade/noise 4790011 stayed at 16 and 15 errors respectively (payloads 4790011 and 4793197).
- Four fresh profiles were selected from 5103001–5103128 by closest RMS magnitude to 5100111 over nominal blocks 0 and 6 without looking at decoder output. The payload/fade/noise triples were 5104044/5103072/5105001, 5104137/5103046/5105002, 5104427/5103022/5105003 and 5104533/5103093/5105004. At −1 dB, two stayed missing and two stayed exact. At +8 dB all four stayed exact. In two additional disjoint −3 dB groups 5105101–5105102 one dual stayed missing and one stayed exact. Both noise controls stayed missing.
- Across these 12 fresh pairs there were seven exact and five missing in both arms. Zero gains, exact losses, new wrongs or null accepts. Four full delivered blocks underwent search, all already correct. None triggered a novel winner. Two more searches occurred on a missing message. No fresh evidence of benefit or of safety when actually editing a block. Instrumented thread CPU totaled 23.655 s stock and 55.351 s shadow. Stock ran first. The prototype includes duplicate scoring, logging and unnecessary work on missing messages. Timing does not qualify deployment.

**Decision.** Keep factor 2 unchanged and reject the consensus rule for advancement. The additional search demonstrated a partial repair with no fresh endpoint gain. Limit further local work to mechanism diagnostics.

## What improved block 6 ranking?

[ablate510.py](ablate510.py) holds the original 3,047-word union fixed. Exactly one word was within two bits of truth. Its one-based rank is measured after scoring. Positive gaps favor the best incorrect word over separately scored truth.

| Gain fit | Incorrect words ahead | Winner errors | Nearest word rank | Gap |
|---|---:|---:|---:|---:|
|Radius 4 constant|52|23|338|+0.005662|
|Radius 12 constant|1|13|85|+0.000486|
|Radius 12 tapered constant|2|13|41|+0.000227|
|Radius 12 linear|2|13|37|+0.002199|
|Radius 12 tapered linear|3|13|40|+0.002038|

Increasing support alone accounts for most of the improvement on this trace. Adding a slope increased the best rival's lead for both weightings. Every method left the original block 0 winner at four errors and ranked truth first when scored separately. On the three exact control blocks all five methods kept truth first. This is a selected-case mechanism comparison. No tested fit would select both correct blocks even if both were available. Expanding the search to include the nearest path's neighbors cannot alone reverse the score gap.

**Next experiment.** On 5101136 / 5100111 / 5102002 block 6 freeze the original union and the receiver's three existing timing grids. Use a radius-12 constant fit with equal weights. Compare central score, mean normalized score over the three grids and scores on each side. Subtract the reference only after ranking. Check whether the one remaining central rival persists and whether a different rival takes its place. Compare against block 0, the matched +8 dB controls and 5101117 / 5100033 / 5102001 block 6. If timing does not explain the loss, decompose the leading rival's held-out loss by symbol and split training and evaluation noise at radius 12. Keep candidate generation frozen until ranking is understood. Do not search thousands of extra neighbors for a word that would still lose. Test any viable rule on fresh active paired controls.

## Reproduction and limitations

Base 3cdd589195828832ca8869ff51f40c14f64a63fa, scripts through db7229cff1bce6c9a4088040827bfbd2cee0db6e on sindri/dsp-research. Linux x86_64, Python 3.12.16 assertions enabled, GCC 14.2.0 C++17 -O2. Synthetic SHORT WID 0, stock factor 2, three preamble frames, 9600 samples/s, Gaussian Doppler 0.5 Hz, −75 Hz, −20 ppm, 300–2700 Hz audio filtering, SNR referenced to 3000 Hz before filtering. Dual controls add a 0.5 ms secondary at −6 dB. Only local synthetic diagnostics. No fleet receipts or exports available for this analysis.

From empty private scratch with SRC the absolute checkout root, build the [prior scratch fixtures](map479-results.md) without running the earlier panels. Keep all generated files outside Git.

```sh
set -e
export PYTHONPATH="$SRC/tests/wid0_integrity"
python3 -c 'import generate,predictive_panel,one478,four479,cross479,union479,model479,lock479,header479,count479,confirm479,map479,shared479,defer479,sys; generate.build(generate.P(sys.argv[1])); predictive_panel.build(); one478.build(); four479.build(); cross479.build(); union479.build(); model479.build(); lock479.build(); header479.build(); count479.build(); confirm479.build(); map479.build(); shared479.build(); defer479.build()' "$SRC"
for s in cross510 slope510 novel510 ablate510
do
    python3 "$PYTHONPATH/$s.py" >"$s.private"
done
```

List rows give block, method, size, nearest errors, count ahead of truth, winner errors and score gap. Cross compares union, recombination and separate two-flip searches. Slope compares union, recombination and one further flip, first with native scoring and then linear scoring. Slope excludes truth from the gap's rival. Ablation rows give block, method in table order from zero, count ahead, winner errors, nearest errors, nearest rank, count within two bits and rival gap. CPU fields use nanoseconds. The shadow arms check decision equality before replay. Neither score agreement nor passing these controls establishes correct delivery on new channels.

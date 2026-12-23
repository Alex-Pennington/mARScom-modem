# WID 0 SHORT · covariance transfer, timing and split votes

December 23, 2026. Local synthetic diagnostics following [the whitening study](white512-results.md). Keep factor 2. Candidate lists and stock EOM are frozen. Raw below means the unweighted residual with the timing-adjusted synthetic passband model and three fitted gain modes.

## Did a different receiver lock cause the regression?

[capture513.py](capture513.py) rebuilt only the two locks needed for new null captures. A is payload 5107032 / fade 5106103 / noise 5113003 at +8 dB, block 4. B is 5122009 / 5121098 / 5123001 at +8 dB, block 8. Both stock EOMs were 360, with 34 and 27 errors. Observed and clean grids match their caches within 1e−11. Reconstructed noise matches the difference within 1e−10. Fit separate lag-12 predictors with loading 0.001 using paired unit nulls 5130001–8, and test on 5130009–12. Reuse the original A fit from 5120001–8 as a third comparison. No target residuals enter the fits.

[cross513.py](cross513.py) holds advances at +1 and +1.5 samples, respectively. Each row shows RMS normalized lag correlation over lags 1–12 on held-out noise and the number of wrong candidates ranked ahead of truth.

| Weighting | A RMS | B RMS | Ahead on A | Ahead on B |
|---|---:|---:|---:|---:|
|Raw|0.218616|0.216421|4|0|
|Original A|0.160965|0.161021|0|5|
|Fresh A|0.161020|0.161316|0|4|
|Fresh B|0.160002|0.159988|0|4|

Reject transfer as the sole explanation. The fresh B fit gave the lowest residual correlation on B, but its 13-error rival led by 0.00203194. With candidate gains and penalty fixed from noisy training, replacing only evaluation samples with clean ones put that rival behind by 0.02632070. In raw A the 14-error rival went from +0.00279826 to −0.03046395. Positive favors the rival. A direct residual calculation reproduced the score differences within 1e−10. This intervention diagnoses the additive contribution on these locks. It cannot supply an operational selection criterion.

5122057 at +3 dB and the two −1 dB controls 5101117 and 5107175 retained the correct word under all four weightings, at advances 0.5, 1 and 0.5 respectively. [spectrum513.py](spectrum513.py) used 128-point Hann windows, 50% overlap and 0.01 mean-power diagonal loading on fresh A. It reduced held-out RMS to 0.164707 / 0.163975 but left truth second on both A and B. Reject.

## Timing and endpoint rule

[refine513.py](refine513.py) holds the top 16 at each blind center and the original gain penalty, then maximizes over ±0.5 sample in eighth-sample steps. With original whitening A was exact at +0.625 and B still had 13 errors at +1.625. Raw A switched from a 14-error to a 20-error word at +0.625. Raw B stayed exact at +1.375. All three controls stayed correct. Reject unconditional fine timing. The switch on A motivates requiring stable raw decisions.

[short513.py](short513.py) preserves all prior adjacent511 edits. On a split, require both radius-four votes to propose the same nonstock word. Require that word to win both the blind raw and profiled raw comparisons. The native replay is checked against stock before editing full blocks. The scoring input excludes reference bits.

Selected calibration: B went from 27 errors to exact. A kept the two prior repairs, with ten errors left after the timing veto. The raw veto kept 4790011 and 4793197 at 16 and 15 errors on fade and noise 4790011 at −1 dB. These four observations informed design. The disjoint criterion is an additional exact gain over adjacent511, with no exact loss, increased error count, new wrong or null acceptance.

## Fresh endpoint validation

Freeze [31e1616](https://github.com/Alex-Pennington/mARScom-modem/commit/31e1616d23b6943289048280209ded0e6ef106d2) before the first new panel. Triples below give payload, fade and noise seeds. For each independent group choose the four closest of 128 simulated magnitude profiles to 5121098 across block 8, before decoding. Cases within a group share inputs. All CPU columns are seconds summed across the group, with the Python selector measured separately from the instrumented native run.

| Group | Stock exact / wrong / missing | Adjacent511 | Short rule | CPU stock / instrumented / selector |
|---|---|---|---|---|
|Four calibration cases|0 / 4 / 0|0 / 4 / 0|1 / 3 / 0|5.54 / 19.78 / 2.40|
|Four new noise draws on B|1 / 2 / 1|2 / 1 / 1|2 / 1 / 1|5.40 / 8.90 / <0.001|
|First disjoint 12|6 / 1 / 5|6 / 1 / 5|7 / 0 / 5|14.91 / 19.19 / 1.14|
|Second disjoint 12|4 / 1 / 7|4 / 1 / 7|4 / 1 / 7|16.83 / 16.83 / <0.001|

- Conditional +8 dB noises 5134001–4 on B. The prior rule repaired 20 errors on the fourth draw. The second draw delivered two errors with no eligible probe.
- First group (+8 and +3 single, +8 null): 5132117 / 5131053 / 5133001, 5132119 / 5131052 / 5133002, 5132227 / 5131038 / 5133003, 5132240 / 5131066 / 5133004. The new edit repaired 23 errors on the last +3 case. Both short votes were exact. Radius-12 center had 19 errors, its mean was correct.
- [Second group](follow513.py) (+3 single, +8 dual, +3 null): 5136006 / 5135051 / 5137001, 5136019 / 5135100 / 5137002, 5136108 / 5135113 / 5137003, 5136220 / 5135009 / 5137004. The 19-error +3 case never reached the selector. No probe fired in this group.

Together there was one extra exact delivery in 24 disjoint comparisons across eight fade groups, zero exact losses, new wrongs or increased errors and zero of eight nulls accepted. Only one incremental edit. Two-sided paired sign p=1 for the single discordance. Keep this as a research candidate. Further qualification needs new failure exposures and implementation cost measurement.

## Why two cases bypassed checks

[bypass513.py](bypass513.py) found the correct word in the block 8 lists on both remaining wrong deliveries. Quality was 0.2625080 and 0.2569865, with first/refined differences of 22 and 24 bits. Both alternate boundaries lost. The four winner error counts were 10/18/10/18 on noise 5134002 and 0/0/0/0 on payload 5136108. The raw top word was exact across all nine offsets on both.

[stable513.py](stable513.py) tests only nonweak zero-delay full payload disagreements where the alternate lost. Keep the stock boundary. Require the same unique raw winner at every offset among the 16 center finalists. This arm runs independently of the short rule. Its comparator applies four-score edits on these same alternate-lost positions. Calibration replay recovered both full 360-bit deliveries, versus one for the comparator. Stock / instrumented / selector CPU was 2.49 / 5.67 / 2.07 s.

**Follow-up frozen at 68ff6ea932640e0c149aa6830941d251a4238ea2.** New noise 5138001–2 on B at +8 and 5138003–4 on 5136108 / 5135113 at +3 yielded two misses and two stock wrongs. Both methods repaired the 11 errors on 5138002. Independent 5139001 and 5139002 (+3 single and null) gave two exact deliveries and two null misses in every arm. CPU totals across eight cases were 10.85 / 12.24 / 0.86 s. These data give no incremental gain over the four-score alternate-lost comparator. Keep the two research arms separate pending independent exposures. No change to defaults.

## Remaining 26 errors

5138004 had block 8 quality 0.2606424 with 20 differing bits between passes and the alternate winning. The complementary short rule vetoed the proposed edit. Of 3,067 candidates, the nearest was five bits away. Short and long votes had 16 and 24 errors respectively. All nine raw timing points around the blind −2 sample boundary picked a 22-error word by error count. [missing513.py](missing513.py) scores truth separately with the original list penalty. At −2 samples, 1,828 raw and 2,546 whitened paths beat truth. At the profiled −1.5, counts were 1,620 and 2,657. At +1, the blind estimate on 5137003 for this same payload and fade, counts fell to 26 and 53. The last comparison changes only template timing post hoc. Both path coverage and ranking fail.

**Next test.** Compare the two identical-fade captures 5137003 and 5138004 on 5136108. Separate fractional timing changes at the receiver from template selection by logging sample positions, clock, carrier and block 7–9 timing corrections. Hold each observation fixed, evaluate its own and the other timing estimate in absolute sample coordinates. Check clean residuals separately. Test a receiver-only timing estimate from adjacent blocks before expanding candidate lists. Reject any new wrong, increased errors, exact loss or null acceptance. Prioritize verified #39 exports. Do not use trial labels in decisions.

## Reproduction

Base aab96702dd6e569dc6bf5b99b6ca00c7480ad22f, scripts through d81b7dad8030e0f13b63eecdfa2add523af72b36. Use [the previous setup](white512-results.md) and existing private caches including null512, trace512, auditshift510, replay512 and grid510. Do not rerun prior panels when caches exist. Python 3.12.16, NumPy 2.3.5, Linux x86_64 GCC 14.2.0 C++17 -O2, assertions enabled. WID 0 SHORT 9600 Hz, −75 Hz, −20 ppm, 0.5 Hz Gaussian two-sigma Doppler, 300–2700 Hz eighth-order edges, SNR referenced to 3000 Hz before filtering. Dual secondary at +0.5 ms and −6 dB. Timing units are 9600 Hz samples. Keep private captures outside Git. The template assumes known synthetic filter and frequency offset. Wall time, memory and production cost remain unqualified.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in capture513 cross513 spectrum513 refine513 short513
do
    python3 "$PYTHONPATH/$name.py"
done
python3 -c 'from short513 import heldout;heldout()'
python3 "$PYTHONPATH/follow513.py"
python3 "$PYTHONPATH/bypass513.py"
python3 "$PYTHONPATH/stable513.py"
python3 -c 'from stable513 import heldout;heldout()'
python3 -c 'from short513 import panel;panel([(5136108,5135113,5138004,"single",3)])'
python3 -c 'from bypass513 import os,audit;os.chdir("bypass513");audit((5136108,5135113,5138004,3,8))'
python3 "$PYTHONPATH/missing513.py"
```


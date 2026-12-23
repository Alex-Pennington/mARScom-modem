# WID 0 SHORT · Separating list omissions from scoring failures

December 23, 2026. Keep factor 2. Reject list expansion as a standalone fix. No fresh panel triggered. These are paired replays of selected failures and controls from [the previous diagnostic](direct479-results.md). They provide no estimate of population frequency and no Sindri fleet result.

## Does the first pass contain a missing repair?

The six delivered comparisons use zero-based block 6, 40 bits, 360-bit EOM. Compare stock against a four-symbol-radius direct residual on the unchanged word plus 1,536 refined paths, then 1,536 first-pass paths, retaining the prior winner on ties. The experimental arm applies the union only on eligible zero-delay blocks. A third list from equally weighted L1-normalized soft observations is diagnostic only. After selection, score the reference separately and count distinct union words strictly above it, including the unchanged option.

| Payload | Fade | Closest errors, first / refined / blended | Stock → refined choice | Above reference |
|---|---|---|---|---|
|4793027|4790011|5 / 0 / 0|25 → 19|58|
|4793058|4791001|4 / 0 / 0|22 → 0|0|
|4793164|4790011|6 / 6 / 6|20 → 12|11|
|4793164|4791001|9 / 4 / 5|24 → 14|11|
|4793197|4790011|9 / 5 / 8|15 → 27|155|
|4793197|4791001|9 / 6 / 7|26 → 23|7|

No union winner changed. The blended list added no exact recovery. The reference was available but lost on 4793027. All four absent references would also have lost if added. Five deliveries stayed wrong. The one exact repair was already present with the refined list. The −3 dB single-path positive control 4760002 block 4 retained its 4 → 0 repair.

## Can a larger list hurt a clean word?

On the +8 dB dual-path control 4760002, forcing the direct score on seven clean blocks proposed one damaging change. On block 4 both lists contained the reference. One extra first-pass word beat it 0.08867085 to 0.08775544, introducing 12 errors in shadow. The actual receiver stayed exact. Quality 0.66167 exceeded the 0.32 gate and the measured delay was +10 samples. This was a forced hazard test, not a delivery regression.

Holding the sample grid fixed at the measured delay, a direct-only fit still proposed 12 errors (gap +0.000771335). Including the measured second template restored the reference. The matched +8 dB single-path control stayed clean. This isolates a model mismatch in this control only. A direct gain with a linear time slope still proposed 12 errors, lost the −3 dB repair (18 errors) and worsened 4793027 from 19 to 26 with no additional exact recovery. Reject the slope.

## Does pulse overlap contaminate gain training?

The transmit and receive root-raised-cosine filters together span ±16 chips. For eight zero-delay probes (the six rows and both single-path controls), removing only the held-out template contribution from training kept the original observations, test grid and radius. All eight retained the same number of words above truth and the same selected error counts. Masking the full ±16-chip margin instead removed nearby training samples. It reduced 4793027 from 58 to 38 words above truth and from 19 to 17 errors, yet turned the −3 dB repair into 18 errors. Reject wider masking. The pulse tails alone do not explain the ranking failure here.

## Does a common gain fit rescue the correct word?

After normal selection, hold the training waveform fixed for all candidates in each four-symbol-radius fit. Use the incoming stock word, the ordinary winner or, only as an offline diagnostic, the known reference. The latter still estimates gains from noisy samples. It does not supply the true channel. Count distinct candidates strictly above the separately scored reference.

| Payload | Fade | Per candidate | Stock fit | Winner fit | Reference fit |
|---|---|---:|---:|---:|---:|
|4793027|4790011|58|1|22|26|
|4793058|4791001|0|0|0|0|
|4793164|4790011|11|210|82|1|
|4793164|4791001|11|508|9|0|
|4793197|4790011|155|92|213|231|
|4793197|4791001|7|8|5|2|

Both 4760002 single controls were zero throughout. On 4793027 the reference-trained gap was still +0.00437819 in favor of an incorrect word. Wrong training decisions alone cannot explain that case. Only 4793164 with fade 4791001 would outrank all listed candidates under reference training (gap −0.00079654), and its reference was unavailable. Neither deployable common fit rescued any failure. No hypothesis here met the repair and clean-control criteria, so retain stock and defer fresh validation.

**Next test.** Is the ranking loss dominated by one noise realization or by repeatable waveform mismatch? On 4793027/fade 4790011 block 6 and the repaired 4793058/fade 4791001, freeze the original template lists, timing, sample grid and normalization convention. Compare the same candidate/reference residual gaps at the original and sign-reversed additive noise and with additive noise removed, leaving the faded waveform intact. Verify the original scores and sample midpoint before interpreting results. Keep this as an offline sensitivity test. If the incorrect word still beats truth without noise, isolate timing and filter response next. Otherwise check the gap on disjoint draws before generalizing. Prioritize private verified Sindri exports on arrival.

## Reproduction

Base ce707ce7cbab8d56f88b2fd60e5def199c251f9e, scripts through ab90164c01e4392434bfd688117a49603257f76a. Linux x86_64, Python 3.12.16 with assertions, GCC 14.2.0, C++17 -O2. Synthetic WID 0 SHORT, 9600 samples/s, 300–2700 Hz passband, −75 Hz, −20 ppm, SNR referenced to 3000 Hz. Selected block 6 uses −1 dB, 0.5 Hz single-path fading and fixed standard-normal draw 4790011. Controls use 1 Hz fading and noise seed 4760002. Dual control has 1 ms spacing and +6 dB secondary. Same audio within each pair. Shadow scripts check unchanged receiver output. No raw data, production changes or pool actions.

In an empty private build directory set SRC to the absolute checkout root and run only the selected diagnostics.

```sh
export PYTHONPATH="$SRC/tests/wid0_integrity"
python3 -c 'import generate,predictive_panel,one478,four479,cross479,sys; generate.build(generate.P(sys.argv[1])); predictive_panel.build(); one478.build(); four479.build(); cross479.build()' "$SRC"
python3 "$PYTHONPATH/union479.py"
python3 "$PYTHONPATH/model479.py"
python3 "$PYTHONPATH/guard479.py"
python3 "$PYTHONPATH/common479.py"
```

Keep output private. In model479 and guard479 the last field maps modes to stock, refined-choice and union errors, count above reference and top minus reference score. Modes 1–5 are direct, measured two-path, direct with slope, full margin, and training-template tail removal. Common479 reports the last two quantities only. No reference information enters receiver choices.

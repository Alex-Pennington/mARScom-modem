# 625 — held-neighborhood coherent pilot residual correction shadow

I13 · Sindri · freeze before results. [624](rake624-results.md) showed both selected wrong-good old rows and all six excised speech rows use fixed one-tap coherent retry. Both wrong codewords have net positive continuous signed support before quantization. The actual coherent estimator computes one FFT-derived phase slope and intercept across each 360-set/4.8 s block. Falsifiable question: does a distinct local residual phase estimate based on the data-invariant Walsh correlation sum, avoiding target/near-target samples, improve that selected word without harming independent exact controls?

Actual public pin c742cd545d02e58e4d5e42a8aeceaa887a60440d. Selected old pairs 11499/10083 and 11524/10070, SIR −25, 75L 450 bytes, +10 dB SNR. New independent 6250101 at −27 and 6250102 at −34, full speech and matched clean same base wanted/noise. Eight distinct waveforms, no seed expansion. Truth used only after both paths and gates computed.

Fixed shadow only inside actual coherent retry. De-rotate each set's sum of four complex correlations by native block phase. On either side of target j, take exactly same-block sets at signed distances 9..24 (omit current and ±8 to avoid local FFT window overlap; native global fit includes current, so this is not entirely independent observation). If each side has ≥8 sets and resultant magnitude ≥0.55×sum magnitude, unit-normalize both complex resultants; require angular disagreement ≤π/6. Circular mean phase `theta=arg(left+right)`, abstain if |theta|>π/4; otherwise multiply native rotation by exp(−i theta). Values predeclared, no data tuning. Keep native soft scale, noise and selection unchanged; if abstaining, use exact native rotation. No shadow change to noncoherent selected native path. This is an observational shadow, not a deployable algorithm; it uses future neighboring sets available in a whole block.

Require actual same selected complete full code replay equal actual native info, code/reencode on scored extent, p/p_block/unreliable, marker, payload, and verdict; calculate shadow using full interleaver extent, native finite traceback and gate. Do not score missing native extent as no adverse outcome; mark unavailable. A fresh independent wrong-good→exact with true EOM and complete paired exact preservation, zero new wrong/false/extra and no guard failure would justify a separate actual native candidate with fresh controls/noise and Pi qualification; old-only improvements or fresh all-exact not acceptance. Any paired exact loss/new wrong rejects this shadow. No actual native delivery changes; no production, pool or breakthrough based on shadow. If no independent positive, advance to distinct C85/I12 integrity mechanism.

## Reproduce

Linux x86_64 GCC14.2 C++17 and Python 3.12. No private artifacts.
```sh
git fetch origin c742cd545d02e58e4d5e42a8aeceaa887a60440d 8441166b4dd64f29d19ceba52734959649945981
mkdir /tmp/phase625-src
git archive c742cd545d02e58e4d5e42a8aeceaa887a60440d third_party/m110-modem | tar -x -C /tmp/phase625-src
python3 -B tests/sindri/89/phase625.py --source /tmp/phase625-src/third_party/m110-modem --root "$PWD" --out /tmp/phase625-run
```
Four old report identities, two matched fresh fingerprints, exact native replay wherever valid; preserve limits in results. Keep raw data out of Git.

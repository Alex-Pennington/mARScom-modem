# 583 — separated earlier-known windows improve grid selection, not safe transfer

**Decision: reject** prospective geometry selection as an admission/prediction rule. Greater clock leverage improves some training geometry choices and one held control, but a close-path control regresses two held directional errors despite passing the independent earlier validation and profile gap. Keep nearest/factor two/all integrity protections. Stop clock/secondary-path selector retuning and advance WID 0 I01/I02/I03 (correct endpoint, corrupted preceding or adjacent blocks; exact controls) from the existing archive. No disputed candidate scored, no native delivery or default changes.

## Frozen setup

Research source at 753473eab68cae79d3b45bd26e76f8592f4c1110; exact public geometry580.py and native appd_rx.h, appd_walsh.h, appe_channel.h matched the local source blob hashes. GCC 14.2, Linux x86-64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, single BLAS/OpenMP thread. 580's independent native known-chip component fixture (public Walsh TX, native clock/analytic real path, audio filter/matched baseband/fractional sample). Four disjoint guarded windows, each 96 observations at T=4 input samples + fractional .25, starting 512/1536/2304/2816; first one or first two separated known windows train, third separately predicts for validation, fourth permanently held. Ten distinct synthetic static sequences 583xxxx, no reused seeds. AWGN real input noise and actual independent sampled covariance load as 580. Fixed grid clocks -40/0/+40 ppm, path delays 0/2/8/19 input samples, nominal 0 ppm/8 samples, +75 Hz CFO, 450–2550 Hz filter. Include fixed, close, ±20 ppm off-grid, 3/9 sample off-grid delay, weak, single and two null controls. Not a native acquisition, fading or EOM test.

Fit static gain by GLS using one vs both earlier known spans; exact real filter covariance and cross-window terms in both forward variance and training/held covariance. No post-hoc averaging or fit on held rows. Pick minimum training chi-square+2k among gain-strength >=9 hypotheses; nominal remains comparator. Optional predeclared ambiguity gate requires training profile score gap >= 2 ln(12) = 4.969813 against every other candidate (not a calibrated p-value). Compare candidate and nominal fit with identical train support for each arm, same eight correlated directions from nominal prediction on each validation and held window. Earlier window gate requires RMS and NLL nondegradation, strict NLL improvement, directional |error| nondegradation and .5<=mean z²<=2. Held gate uses same nondegradation and z² interval independently. No ground truth or held results used to choose geometry. Exact source component errors <3.54e-10 absolute over all four outputs, exact noise-operator check retained.

## Paired prospective result

| Earlier training | Nominal strict | Train-selected strict | Validation-gated strict | Also profile-gated | Exact grid choice (8 signals, includes off-grid) | Gates enabled |
|---|---:|---:|---:|---:|---:|---:|
| One window | 2/10 | 3/10 | 2/10 | 2/10 | 3/8 | 0 |
| Two separated | 2/10 | 3/10 | 3/10 | 3/10 | 6/8 | 2 |

The 6/8 vs 3/8 model selection count credits exact grid choices only (off-grid cases cannot count as exact), not correct decodes. 5830101, model-matched dual +40 ppm/19 samples, gains a strict held pass with two earlier windows; RMS .70323→.05107 (-92.74%), mean z² 150.664→.8073, NLL 72.4705→-2.4580, 0/8 direction losses. Other activated control 5830201 (true +40 ppm / 2-sample secondary) has held RMS .53094→.05074, z² 66.512→.6091, NLL 30.5140→-2.4336, but **2/8 absolute directional residuals worsen**. Its independent validation gate had zero directional losses, profile gap 6.817 >4.97, so profile gap fails to prevent the held regression. No net pass count justifies any such loss.

The second model-matched dual 5830102 gets correct grid choice from two windows but held 2/8 directions worsen and gap only 1.149; no activation. In the -20 ppm/9-sample off-grid condition 5830203, both selectors choose +40 ppm/8 samples (two-window gap 30.645), despite poor future transfer; validation correctly rejects. Weak/single controls stay inactive; both nulls have zero eligible geometry and abstain in both arms. One-window and two-window strict null comparisons have 1/2 calibrated; no claim that true nulls are generally calibrated.

No additional testing of 4900000/4806902, 20,720-pair endpoint study, native acquisition, fading/real RF, payload truth or cost acceptance. Correlated projections are not independent bits. No breakthrough.

## Reproduce

At the revision containing this file and geometry583.py, from fresh public checkout (or same exact verified source files), Python3 with NumPy, SciPy and g++.

```sh
git clone --branch sindri/dsp-research https://github.com/Alex-Pennington/mARScom-modem.git modem
cd modem
git switch --detach <report-commit>
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B tests/wid0_integrity/geometry583.py --root "$PWD" > /tmp/geometry583-local.jsonl
```

Expected exact row identities and gates as above, max source difference <1e-7 absolute, rounded projections within 1e-4 on comparable build. CPU measured inside the Python fixture only ~4.87s on this run, not receiver overhead or a performance claim. Outputs, random rows and local compiled fixture stay outside Git.

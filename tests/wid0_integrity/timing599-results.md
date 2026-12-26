# 599 — waveform-rendered timing disturbance, native mixed-state curvature

**Decision (2026-12-26): reject the predeclared early curvature warning for admission; retain weak-channel timing sensitivity as a causal diagnostic, not a wrong-EOM explanation.** This is a small public synthetic x86_64 study, not a policy or delivery improvement. No receiver defaults, decisions, thresholds or integrity gates changed.

## Falsifiable test

595–596 found weak-channel artificial timing-state faults can lose EOM. Here alter the actual rendered waveform, not receiver state. Four fresh independent public seeds (5990101/0103 raw SNR −6 dB, 5990102/0104 −12 dB), 240-bit random payload, same synthetic seven-word transmitter, .55 amplitude echo at +10 samples, same noise per seed (raw SNR relative to clean signal). At the second word, starting two symbols in, apply ±3.6 samples (±0.9 chips): raised-cosine one-symbol step or 24-symbol ramp, then taper over eight symbols beyond that word. Hilbert analytic signal with cubic fractional interpolation and carrier rotation compensated (1800 Hz); phase-only twin applies matched carrier rotation without moving the envelope, and null is same noise without signal. These are intentionally adverse known rendering controls, not a claim about natural channel probability.

Native center magnitude uses pre-PLL update frequency; left and right use post-update frequency. Log the native selected center hypothesis, all four Walsh hypotheses and three coherent magnitude triplets at the same timing state: pre/pre/pre, native mixed, and post/post/post. Compare the pre-state triplet of the independently logged public TX dibit offline; no truth to RX. Reproduce the native clipped parabolic update exactly (assert error <1e-10). Frozen warning: >=4 of eight target symbols 2–9 nonconcave or normalized absolute vertex >=0.8. A useful warning must separate actual target-word damage and missing EOM from controls, not just detect synthetic perturbation. Also inspect full target-word errors at first/refined/final stages. No scored disputed target or alternative admission.

## Paired and identity checks

All 32 trace-off/on output strings identical, 28 non-null second words available. All 24 perturbed paired prior native states and first-word decoded outcomes identical to their baseline, 24/24 target input fingerprints differ. Four baselines exact, four noise-only no acquisition or EOM. The first execution completed trace assertions but lost the final JSON due to NumPy scalar serialization; recovered the same bounded deterministic study with incremental observation output and scalar conversion. No scientific change and no counting the incomplete execution again.

| Arm | Exact −6 dB /4 (base /2) | Exact −12 dB /4 (base /2) | Exact total | Baseline exact losses | Wrong complete EOM |
|---|---:|---:|---:|---:|---:|
| Base | 2/2 | 2/2 | 4/4 | — | 0 |
| Step ± | 4/4 | 0/4 | 4/8 | 4 | 0 |
| Ramp ± | 4/4 | 3/4 | 7/8 | 1 | 0 |
| Phase ± | 4/4 | 4/4 | 8/8 | 0 | 0 |
| Noise only | 0/2 | 0/2 | 0/4 | not applicable | 0 |

Five exact→no-EOM losses by deliberate waveform perturbation, no newly wrong complete delivery. Weak steps: 5990102 + 24→23→23 target errors, − 15→0→0 yet later no endpoint; 5990104 + 22→19→19, − 18→19→19; weak 5990104 positive ramp 18→19→19. Three remaining weak ramp arms initially wrong target word (17/10/22), all refine to exact with complete payload. All first target words of strong/phase/base controls exact. Do not conflate target-word failure and EOM failure.

## Warning / geometry comparison

All counts below are paired rows within **four** seeds, not independent Bernoulli samples.

| Criterion | Native early warning true | TX-known early warning true |
|---|---:|---:|
| Missing EOM | 2/5 | 5/5 |
| Complete exact EOM | 10/23 | 12/23 |
| Initially wrong target word | 4/8 | 8/8 |
| Initially exact target word | 8/20 | 9/20 |
| Final wrong target word | 2/4 | 4/4 |
| Final exact target word | 10/24 | 13/24 |

Across the 28 observed target words (1,120 symbol observations, correlated), native decision magnitude winner differs from known TX dibit at 344 symbols; combined coherent winner at 192. In early windows (224 symbols) 60/68 respectively. Mixed→all-pre concavity sign changes 2/1120 (1/224 early); mixed→all-post 5/1120 (2/224 early). Mean absolute native mixed versus same-pre normalized vertex difference .00792 (early .01237); pre-state chosen versus TX-known .19774 (early .14630); chosen-versus-reference vertex sign agrees at 851/1120 (178/224 early). Native curvature mixing has small measured impact here relative to hypothesis dependence; the warning fails even with inaccessible known dibits (many exact controls flagged). No basis for changing native loop or bypassing recovery eligibility.

## Next

I02/W0 still open: waveform-induced weak timing can produce non-delivery, but no demonstrated causal path to a wrong **complete EOM**. Reject early curvature as a classifier and reject replacing native triplet based on this result. Next bounded W0: test **decision-marginalized** timing innovation (sum of squared magnitude over all four hypotheses, pre-frequency same-state neighborhood) versus native selected and independently known reference on newly disjoint seed pairs; measure normalized shift direction/offset against known waveform-rendered ± fractional timing and phase-only/noise controls. Stratify selected-hypothesis error; require held timing displacement direction and magnitude/uncertainty improved on same geometry, no degraded exact or phase controls. If no separation, advance alternative channel history evidence, never tune against known EOM wrong targets. Need independent target-time useful path evidence before any secondary-finger activation. Nearest/factor two, all integrity gates retained. C85 pass-A provenance next ranked. 

## Reproduce

Public prerequisite [595–596](carry595-results.md); tested copied prepared 596 source and freshly compiled 599. Linux x86_64 g++ 14.2, C++17 -O2 -ffp-contract=off, Python 3.12.16 NumPy 2.3.5 SciPy 1.17.0. Source checkpoint 1fff55e86dee68a7070ffbbc87fd90f553e6b09a and current research branch. From repo root:
```sh
python tests/wid0_integrity/timing599.py --root . --out /tmp/timing599
# use fresh output directory each time; observations.jsonl and stdout contain aggregate diagnostic rows
```
Full public clean-clone reproduction not yet independently run. No raw payload, waveform, traces, private evidence, binaries or caches in Git. No production qualification or breakthrough.

# 582 — independent initial header separates small phase error, not phase-step aliases

Decision: **reject as a mode/edge or payload admission rule.** Preserve all existing clean, raw, continuation and integrity guards. No modem implementation/default change. The initial header is useful *conditional* evidence when coherent; it cannot certify the mode of subsequent payload/probes. An actual new normal-waveform wrong first is tracked below.

## Freeze, method and controls

Source research checkpoint `6a97a70be053c3dd754d54bdd18c1553d400fc6c`; the source, paired generator, native component and 555/556/560/561 dependencies were checked against the branch. The first fresh panel used a retained 557 build helper whose generated paired.cpp differs in one conditional from the public helper; with SINDRI_557=1 for every run the branches are exactly equivalent. The second disjoint actual-step panel used the byte-matching public helper; the generated receiver translation units are byte-identical. The optional TX stress is scratch-only; with no step the symbol loop is unchanged. Linux x86-64, GCC 14.2.0, Python 3.12.16. Synthetic continuous local TX and 300–2700 Hz audio filter; native 36 dB AWGN/Poor presets, eight fresh seed groups 5820001..5820701 in steps of 100, stock policy with 557 research continuation wrapper. Each has same-seed short/longer-prefix twins, mixed 3200S / same 6400S following burst, truncated modulated decoy or pure noise. Twins share signal/fade seeds; do not treat them as independent trial groups.

Receiver hook runs **before** native header mode selection: native timing origin, frequency and phase refined from sync, search ±6 T/2 on first 92 known sync symbols only, 13 complex taps, then freeze lag. Arm 0 predicts untouched second sync half and both fixed 32-symbol header spans directly. Arm 1 validates held sync and independently fits 20 known symbols at the outer edge of each fixed header span; the remaining 12 symbols per span are scored without refit, then linearly interpolate signed taps to each dibit center. Each span is guarded by six half-samples on both sides for the 13-tap model. No A/B payload or mode decision used. For each of the 31 legal native modes, score the three held 13-symbol Barker dibits, 13 raw T/2 observations per dibit after guards, identical time support for every hypothesis; require every score 1 - residual/input energy >= .40 and all independent known-span checks >= .40. No scoring if full support unavailable. Test frozen 0, ±15, ±90, 180° held-prediction rotations (not receiver changes); require unique actual mode and no wrong qualified hypotheses, also abstain on missing observations. Truth only joins traces to first/next waveforms after scoring (first nominal sample 2400 ±480 and actual synthetic join ±480). All repeated same-start diagnostic rows deduplicated. The clipping control actually truncates the raw vector before the fixed tail; availability rejects it.

## Results

| Observed header or negative control | Count | Fixed sync unique correct at 0 and ±15° | Local bracket unique correct at 0 and ±15° |
|---|---:|---:|---:|
| Initial AWGN | 8/8 | 8/8 | 8/8 |
| Initial Poor | 8/8 | 8/8 | 8/8 |
| Real next burst | 6/8 observed | 6/6 | 6/6 |
| Truncated modulated decoy | 3/4 observed | 3/3 header identity only | 3/3 header identity only |
| Noise tail | 0/4 observed | 0 qualified | 0 qualified |
| Off-window detector candidates | 2 | 0 qualified | 0 qualified |

One off-window candidate had incomplete actual observations, the other failed both known-only gates; all 26 full header clip controls (25 true header observations and one false candidate) reject. No missing observations substituted. Across the 16 initial rows the worst per-dibit minimum score is .7743 sync / .7928 bracket at zero phase, .5492/.7417 over ±15°. Across nine observed next headers (including genuine headers on three truncated decoys) .6933/.6877 at zero, .5113/.5912 over ±15°. No wrong mode at these small perturbations.

However, 68/75 large-rotation conditions (25 correlated header observations × three rotations) in **each** arm qualify a unique wrong mode. All 16 initial 6400S headers qualify distinct wrong legal modes at +90, -90 and 180° predicted phase (8000S, 6400M and 8000M respectively). The native D0–D2 code uses three QPSK rate/interleaver dibits; of 31 legal triples, **26/31** rotated +90°, 180° or -90° remain legal in each rotation. Fixed known spans do not encode the middle mode; a piecewise phase jump limited to the middle three dibits can be indistinguishable under guarded support. This is separate from the six-mini-probe sign ambiguity of 581.

### Disjoint actual rendered step controls

Two new seed groups 5821001 AWGN and 5821101 Poor, same short/longer-prefix twin generation and mixed 3200S next burst. Render normal, +90° and 180° step on **only** the 39 initial data-bearing mode symbols of intended 6400S before native pulse shaping. The known fixed spans and payload/probes stay 6400S. This is deliberate nonstandard diagnostic stress, not a compliant TX or estimate of field frequency. Four intact controls qualify 6400S, all four +90° qualify 6400M and all four 180° qualify 8000M, in both arms at zero and ±15° prediction shift. No wrong clean delivery on any of the eight deliberately malformed stress inputs (native firsts all unclean); this does **not** make the header-only qualification safe. Three following clean/exact identities on unstepped waveforms become zero on each stress arm; that is sensitivity to changed waveform, **not** a receiver regression.

### New normal-waveform C85 residual (not the phase-stress arm)

On 5821101 `continuous_earlier_block` without step: intended 7,432 bits; selected B clean reports 6,864 bits, all 6,864 shared bits correct, embedded marker at 6,864; following 3200S is clean exact. Initial header uniquely 6400S in both arms (minimum zero-rotation dibit .9238/.9188). A processed 18 frames / two blocks and marks 7,432; B selects one block and marker 6,864; hard A/B shared stream differs in 3,542/6,912 bits, so correct A marker alone does NOT prove its payload. A retained processed end 24,225 samples, actual join 24,277, independently acquired 3200S at 24,302. Native known-pilot 561 diagnostic has continuation at first boundary 13,897 and next sync near second boundary 24,231 (fixed held next sync score .9285, header head/tail .9027/.8832). The existing wrapper skips bounded replay because a following acquisition is near the retained A processed end, despite B's selected one-block extent. This is a specific *new* instance of the archived selected-vs-processed extent risk; no replay or admission change tested yet. Add to C85 open residuals without restarting the prior six. Next falsifiable test: log paired selected-mode block boundary independently of processed/busy end; on this seed only run the existing bounded replay in diagnostic-only mode despite the skip and compare exact payload/paired controls, never admit on header/extent alone; then disjoint short/full/decoy and normal mixed joins if useful. Preserve 49/49, direct25, stock21 by individual identity and all integrity gates before any candidate acceptance.

## Reproduction

Public checkout at the revision containing this report; all generated data remain in fresh scratch directories outside Git.

```sh
git clone --branch sindri/dsp-research https://github.com/Alex-Pennington/mARScom-modem.git modem
cd modem
# Pin this report's commit (or descendant with identical scripts/native source).
git switch --detach <report-commit>
o=$(mktemp -d)
python3 -B tests/sindri/85/header582.py --root "$PWD" --out "$o/normal" --phase run
python3 -B tests/sindri/85/header582.py --root "$PWD" --out "$o/normal" --phase summarize > "$o/normal-summary.jsonl"
python3 -B tests/sindri/85/header582.py --root "$PWD" --out "$o/step" --phase phase-controls
python3 -B tests/sindri/85/header582.py --root "$PWD" --out "$o/step" --phase summarize > "$o/step-summary.jsonl"
```

The script checks mode-span identity, raw availability and same-start trace consistency. Match the counts above, mode IDs exactly; rounded score tolerances 1e-4 on equivalent x86 build. No independent transmitter, actual channel step frequency, native ARM64/live, complete 49 primary rerun, receiver CPU/RSS qualification or full fresh-clone/interoperability acceptance. No newly validated improvement or breakthrough issue. Keep test-only files, no raw outputs in Git.

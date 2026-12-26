# 593 — Walsh refinement neighbor training provenance

2026-12-26 · Bounded offline diagnostic · No decoded candidate, recovery change, or production/default change.

## Falsifiable question

Does bilateral cancellation or inactive-neighbor training weight distinguish harmful first-pass-to-refined changes from beneficial ones? Freeze a sufficient-separation screen: normalized cancellation >= .25 or inactive extra-finger training weight fraction >= .25. Require all observed harmful changes flagged and zero beneficial flags, including previously known earlier-word controls. Separately measure an active-neighbor-only shadow **coded-sign** rescore on prior full first-pass-exact words and fresh known words only; require no lost correct signs, not merely an average gain. Do not score/rank disputed payload words or alter any live decoder decisions.

At each actually used native finger and symbol the original first-pass decision-directed training sums over offsets ±8 (excluding current symbol), with triangular weights 9-|offset|. Count weights from inactive neighbor fingers, weighted magnitude, effective active sample count (sum w)^2/sum(w^2), and left/right complex gain cancellation (|L|+|R|-|L+R|)/(|L|+|R|), summing numerators and denominators before division. Current-finger selection is unchanged. A runtime invariant verifies that the separated sums reconstruct the original gain and weight. Active-only shadow omits training observations where that neighbor was not used; it does not change native scores. The synthetic reencoder uses the same TX definitions, not an independent transmitter.

## Verified retained diagnostic coverage

Nine unique verified stored waveforms in two previously matched exact/wrong strata give all 14 refinement-changing blocks (not an unbiased sample or 14 independent waveforms). Native output off/on equals the archived result for 9/9. The actual first-pass and refined 40-bit states, before the recovery gate, match archive words for 30/30 observed target or permitted prior blocks; no missing/mismatched states. No private rows, inputs, case identifiers, or decoded bits published.

| Class | Blocks flagged / observed | Median cancellation | Median inactive extra weight (available) | First/refined/final payload bit errors |
|---|---:|---:|---:|---:|
| Wrong-complete, harmful refinement | 2/3 | .05221 | .29540 (3/3) | 59/71/58 |
| Wrong-complete, beneficial refinement | 2/3 | .03970 | .51706 (2/3) | 69/40/50 |
| Exact-complete, beneficial refinement | 7/8 | .06143 | .28171 (7/8) | 140/17/0 |

The prior-only alert (two immediately preceding metric records) identifies 1/3 harmful, 0/3 wrong-beneficial, 3/5 observable exact-beneficial; three exact histories absent. Restricting to prior full first-pass-exact words leaves 1/2 harmful, 0/3 wrong-beneficial, 0/2 exact-beneficial; missing histories are not negatives. Median effective active observations are 10.69, 10.78 and 10.07 by row, respectively (weighted effective count, not independent sample size). These overlap. Active-only coded-sign shadow on 16 permissible preceding words changes 17 native errors to 20, 0 corrected signs and 3 newly wrong signs in one word. This is an observed shadow regression, **not** a delivered payload regression.

## Disjoint known-word pairs

Two fresh seeds 5930101/5930102, 240 information bits, 9600 sample/s, shared exact direct waveform and white-noise draw per seed (noise power +3 dB relative to active direct waveform mean). Delayed path at +10 samples: strong coefficient +.65, weak +.04, flip +.65 to -.65 halfway through first payload word; null noise only. All six non-null are fully exact at identical native off/on output, both nulls acquire but never report EOM. All 12 designated known first/second words observable. Strong and flip 0/8 flags; weak 2/4 flags (both first words), all despite exact delivery. Native and active-only shadow 0/960 coded-sign errors, 0 gains/losses. Cancellation of the flip first word .05081/.04991 is below the sufficient .25 screen. Fresh pairs are synthetic controls, not statistically sufficient acceptance, and no target-word shadow was computed.

## Decision

Reject bilateral-cancellation/inactive-weight sufficiency and active-only substitution. Harmful/beneficial overlap plus actual sign losses on earlier known words prevents promoting a candidate. Leave I03 and I01 open; no new gate, no target candidate scoring, no weakening nearest/factor-two or integrity controls. Next ranked cross-line work C85 first-stage CIR/feedback isolation. Next W0 I02: audit adjacent corrupted blocks at the native block boundary; distinguish error persistence from carry-in (committed earlier vs current state) with direct state/provenance trace and matched exact adjacent controls, no alternate payload ranking or marker-only admission.

## Reproduction

Native headers and helpers matched the public branch HEAD 456f661f4b59720db84b40fa285f022f9248889f (native code unchanged by the scope-only commit). Linux x86_64; g++ 14.2.0 C++17 -O2 -ffp-contract=off, Python 3.12.16, NumPy 2.3.5. From repository root:

```sh
python tests/wid0_integrity/neighbor593.py --root . --out /tmp/w593 --phase fresh
# Authorized verified trace529-format archive only; never copy inputs to Git.
python tests/wid0_integrity/neighbor593.py --root . --out /tmp/w593 --phase archive --archive /path/to/authorized/archive
```

Use a fresh output directory for a different source pin. Public synthetic reproduction is provided; the archived summary requires private evidence and is not independently public-reproducible. No full statistical, architecture, delivery, interoperability or frozen pool acceptance claimed. No pool submission.

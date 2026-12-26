# WID 0 SHORT · why the held-out score reversed

**December 25, 2026.** Retain factor 2, the native receiver and all delivery vetoes. A smoother estimate of two complex gains is worth further investigation as a fallback on abstentions. It identified the exact word on 5420505 B1 and gained one correct word on eight new conditional draws. The original message remains ineligible. There is no demonstrated fresh message gain.

## What the original receiver did

On 5420505 at −5 dB, 2 ms equal-power paths, 450–2550 Hz passband, +75 Hz and +20 ppm, the first, refined and recovered B1 words had 22, 26 and 21 errors. At B10 refinement removed six errors and recovery preserved that word. Two separated disputes correctly stopped compact539. The final EOM was at bit 472.

[Isolated replay](attribute543.py) checked the stock veto before evaluating a hypothetical change. The selected B1 word came from both frequency-corrected centers. It beat the three native passes by 23.987, 18.262 and 2.858 per thousand on the native metric. In a private replay, changing just that word removed all 21 errors. The entire remaining payload, natural marker, endpoint, block and recovery counters matched. No other word was edited. This localizes the corruption. It does not justify bypassing the separated-disputes stop.

## Why the earlier guard fired

[Freeze](freeze543.py) reconstructed the archived timing, digest, noise scale, carrier rotation and candidate lists before scoring. [Decomposition](decompose543.py) held each observed leader and its most threatening rival fixed. At each test interval it fit the same two complex gains on clean or noisy training samples, then evaluated each frozen fit on clean or noisy observations. Let C, T, G and B denote clean, test-only noise, training-only noise and both. The four terms below are C, T−C, G−C and B−G−T+C. Their sum reproduces the deleted margin within 1e−8. Positive favors the original leader. All margins use 1,000 times residual energy difference divided by full observed center energy. Intervals and blocks are zero-based.

| 5420605 radius | Deleted interval | Full | Clean | Test term | Training term | Interaction | Deleted | Refit after exclusion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 24 | 2.922 | 52.459 | −33.702 | 3.157 | −25.121 | −3.207 | −5.237 |
| 5 | 33 | 2.528 | 36.008 | −29.144 | −0.863 | −10.033 | −4.032 | −4.607 |

Both rivals had 20 errors. The known synthetic channel favored truth over them by 38.487 and 34.290 nats at the original fixed noise scale. Clean training still led by 18.757 and 6.864 on noisy tests. The interaction with noisy training reversed both margins. Excluding the deleted interval and guard from every local fit worsened both. Reject that local remedy. These swaps condition on the chosen words and timing. They do not identify independent causal effects or supply a receiver input.

| Other innovation | Truth listed | Leader errors at radii 3 / 5 | Deleted indices | Deleted leads | Refit leads |
| --- | --- | --- | --- | --- | --- |
| 5426002 | No | 19 / 5 | 1 / 19 | −4.454 / −2.054 | −4.419 / −1.985 |
| 5426024 | Yes | 21 / 21 | 26 / 29 | −0.182 / −0.935 | −1.704 / −1.077 |
| 5425008 | Yes | 0 / 0 | 11 / 34 | 13.320 / 10.693 | 13.041 / 11.561 |
| 5425041 | Yes | 0 / 0 | 4 / 4 | 2.273 / 3.314 | 4.179 / 3.237 |

## Smooth gain alternative

[Smooth fit](smooth543.py) trains a complex quadratic per path outside each guarded interval, using the whole remaining block. [Support](support543.py) uses six original lists plus two corrected centers and retains native passes on the original. The rotation comes from the two adjacent agreed words. [Nested omissions](omit543.py) exclude both guarded regions from every training fit, scoring the other 39 intervals against every rival. Lists and rotation remain fixed. Diagonal scores match the original held-out fit. Direct sample-mask least squares check the closest rivals and leaders at the worst omissions.

| Innovation | Words | Errors shared / own / half | Minimum refit lead shared / own / half |
| --- | ---: | --- | --- |
| 5420605 | 539 | 0 / 0 / 0 | 5.299 / 2.459 / 5.539 |
| 5426002 | 619 | 5 / 5 / 5 | 0.807 / −3.291 / −0.371 |
| 5426024 | 646 | 23 / 11 / 9 | −3.615 / −1.067 / −3.082 |
| 5425008 | 660 | 0 / 0 / 0 | 2.010 / 11.138 / 8.625 |
| 5425041 | 520 | 0 / 0 / 0 | −5.332 / 8.216 / 5.712 |

The shared fit alone stayed stable on a five-error word supported only by the aligned family. It was unstable on protected 5425041. Require all three nominal winners to agree and both families to list the word. Require the word-specific and equal-mixture fits to survive both score removal and full refitting with lead above 1e−7. These predictors share samples and are correlated.

## Frozen conditional checks

[Paired screen](paired543.py) at 1dd7518ee01cdcbff2db72b56d52333a187fd2f8 used 5431001–08, two innovations each on 5420505 B1, 5411503 B5, 5420502 B5 and 5410501 B4 in order. Each signal was paired with its own noise alone. The four neighbor estimates were +2, +1.125, +0.25 and +1.125 Hz. Identical eight-list unions were used by both arms. No archived stock proposals entered these new draws.

Union542 chose five correct words. Smooth scoring chose six, the same six as using it only after abstention. The extra exact word was 5431001. Both methods abstained on 5431002 (truth present) and 5431004 (absent). Zero lost correct, wrong or null picks in either comparison. CPU across 16 grids was 4.27 seconds for union and 15.76 for standalone smooth including direct numerical checks, excluding proposal generation. These timings do not measure deployed cost. The two comparisons share observations. Only target noise changed. No acquisition, native veto, decoder pass generation or EOM was tested on these draws.

[Labelled ranks](attribute543.py) split the earlier abstentions. On 5426002 adding truth diagnostically put it first under all three nominal scores. On 5426024 it was already present and ranked 36, 22 and 21 despite ranking first on clean observations and beating the local winner by 19.44 nats on the known synthetic channel. [Depth](depth543.py) found truth at ranks five and four within its initial state on the two corrected centers of 5426002. Widths eight and 24 both recovered it without label injection. This is retrospective.

[Conditional depth screen](reserve543.py) at da7e53c0ea8a669b1854e0567e6320c69d5e1b3a used 5432001–04, one new innovation per lock in the same order. Union accepted three exact words. The width-two fallback added the first case. Thus no signal reached the width-eight stage. All four paired nulls reached it and none passed. On 5432004 noise the nominal leaders agreed after widening but lacked support from both families. Additional CPU for widening and rescoring the four nulls was 3.44 seconds. Zero incremental gains, losses, wrong or null picks. Close this screen and retain width two. Effect on abstaining signals remains unmeasured. Do not pool the two adaptive screens as a population estimate.

## Reproduction

Start from [541/542](guarded541-results.md) at d67dd2c41127deabe9695a3aed6ea420d25b598a with its private probes and completed captures, including delivered538, suffix532, noise537, clock537 and channel542. Use the synthetic harness at cfe6fb9130ac96556e3358390fef26f396f9be6f. The four payload IDs above correspond to fade IDs 5420077, 5411137, 5420152 and 5410149 with original noise 5420605, 5411603, 5420602 and 5410601. Reuse the archived inputs and set PYTHONPATH to the absolute tests/wid0_integrity directory. The following commands run from private scratch. Keep traces, binaries, caches and task exports outside Git. This is a reproduction recipe, not an extension of either screen.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in freeze decompose smooth support omit paired attribute depth reserve
do
    python -m "${step}543"
done
```

Local x86_64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17, GCC 14.2. Stock probe flags include -std=c++17 -O2 -static -ffp-contract=off -pthread -DM110D_WALSH_FING_THR=2.0. Use [the previous pool evidence](guarded541-results.md) for the separate native endpoint study. The controller summary still fails the frozen acceptance rules. No private task exports were available for independent verification. Neither scoring test is a Sindri result.

## Delivery eligibility and next experiment

[Original-row audit](eligibility543.py) at 7d9e15522967fcfcb6c82f1397bcf99856a009ab runs with `python -m eligibility543` after the earlier steps. Can the second dispute be independently confirmed from complete neighbors? No. For 5420505 B10 only 32 payload bits remain in B11. The two-complete-neighbor rule cannot certify B10. Reject this route without using a partial word. On protected 5390504 B2 and B3 each had a disputed neighbor. On 5351501 B7 the lag was zero. All three stopped before fitting. With the actual stock passes included, smooth scoring picked truth for 5411503 B5 but lost to the native recovery by 0.43233 per thousand, so the native veto holds. On 5410501 B4 it picked truth with a 21.4004 lead, duplicating the earlier guarded gain.

Next test whether any incremental opportunity survives all guards. Instrument a shadow fallback only after guarded541 abstains on one disputed, complete interior word with two complete agreed neighbors and nonzero lag. Count each gate separately on already cached SHORT records before decoding anything new. Preserve native passes, both families, the native veto, separated-dispute and pending stops, suffix and natural marker checks. Compare stock, guarded and fallback on identical inputs. If a unique safe change survives, verify the entire parser output and freeze a bounded disjoint message check including single-path and noise controls. Require an incremental exact gain, no exact loss, new wrong, worsened payload or control change. If no opportunity survives, inspect the first veto and the 5426024 noisy ranking failure without weakening the veto. Keep the conditional screens closed and leave large validation to Sindri.

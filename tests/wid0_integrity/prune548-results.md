# WID 0 candidate pruning and held-out rivals

December 26, 2026. Keep factor 2 and all delivery protections. Close the shared-gain proposal. It recovered both missing candidates at fixed sampling, but failed on the positive control. The eight fresh noise draws below test word mechanisms on two reused locks. No new complete message result or modem change.

## Where the correct word disappeared

[State audit](prune548.py) reconstructs the original eight width-two lists and checks their digit scores against a direct waveform calculation. Columns within each cell are early, center, late and carrier-corrected center. Each rank is one plus the number of strictly better words in the same closing state. A rank above two is a miss.

| Draw and pulse family | Max-log ranks | Joint ranks before pruning | First excluded depth, 0 if retained |
|---|---|---|---|
| 5471002 native control | 21268, 35, 1, 2 | 852, 2, 1, 1 | 26, 39, 0, 0 |
| 5471002 translated | 4, 4, 4, 2 | 1, 1, 1, 1 | 39, 39, 39, 0 |
| 5471003 native | 3, 20, 103, 18 | 1, 1, 1, 1 | 36, 25, 17, 25 |
| 5471003 translated | 1, 1, 1, 1 | 1, 1, 1, 1 | 0, 0, 0, 0 |
| 5471004 native | 2, 3, 4, 4 | 1, 1, 1, 1 | 0, 31, 31, 31 |
| 5471004 translated | 3, 3, 3, 3 | 1, 1, 1, 1 | 31, 31, 31, 31 |

A digit's two coded bits arrive at different trellis steps. Raise one cell until the two diagonal sums match. This gives a separable upper bound. Subtract the exact excess when both bits are known and prune using the best additive suffix returning to the start. Each closing state has 2^34 paths. [Verification](verify548.py) compared both ranks with exhaustive enumeration of 16,384 alternatives on five fixtures. All ten checks passed.

The correct word beat both same-state survivors on every missing family list. Rescoring only survivors cannot bring it back. Across all 64 states the native word on 5471003 ranked **1, 1, 4, 1** by joint score. Against the 128 survivors it would rank 1, 1, 2, 1. The translated word on 5471004 ranked **38, 43, 43, 84** globally and 9, 11, 10, 20 against survivors. Joint pruning alone cannot make that word the overall winner. These are exact ranks for the sum of four-way digit scores, without a claim of optimal waveform likelihood.

For 5472003 noise, the prior false nomination lost to both same-state survivors on all eight lists. Only lower bounds were computed for that decoy using the two survivors plus a 4,096-word subset. Noise has no correct word.

## Can one gain trajectory restore both?

[Gain comparison](cross548.py) fixes the observed samples and transports two complex path gains by least squares between pulse bases at native −10 and translated −9.75 samples. The template loss includes the common component and the uniform mean squared centered response. No received labels enter this projection. The five columns in the program output use native and translated quadratic gains at the original carrier, both refitted at the two-word carrier, then translated history gains projected as needed. Very poor crossed fits exceeding 200,000 active prefixes report only a verified width-two miss. Removing the joint interaction before the bit reduction missed both target words on all eight lists.

[Center comparison](driver548.py) separated the effects. On 5471003 the native word had global joint rank one even before gain changes. Re-estimating carrier alone left max-log rank 18 in its state. On 5471004, carrier refitting restored translated max-log rank one but a listed rival still led by 17.31 joint units. Whitening just the cropped intervals with original gains put the translated word first globally, yet all 128 native survivors beat the correct 5471003 word under that treatment. Never compare absolute scores across weightings.

The history gain gave rank one within state in both families at all three fixed sampling positions on all three signals with full support. This result uses a stitched trajectory. [Guard tests](guard548.py) restricted scoring to the excluded interval to avoid adjacent training leakage. All six mapped lists per signal contained the correct word. They share an estimator and cannot replace independent original support.

| Draw | Original native / translated | Single-score failures | Refit failures | Split wins against nearest rival |
|---|---|---:|---:|---:|
| 5471002 | yes / yes | 4 | 4 | 11/12 |
| 5471003 | no / yes | 1 | 1 | 11/12 |
| 5471004 | yes / no | 11 | 9 | 12/12 |
| 5472003 noise | no / no | 240 | 240 | 1/12 |

Each failure column covers 40 omissions × 3 timings × 2 pulse families. The noise nomination appeared in zero mapped lists and lost to the zero model on common-component prediction. On 5471004 neither family won any of six splits against **all** rivals, even though every split beat the corresponding full-score runner-up. Reject a nearest-rival check.

## Why a partial repair can look harmful

[Archived comparisons](rival548.py) include first, refined and recovered native passes, all eight original lists and the three whitened history lists. Score on the full word first. Compare the same nominee with all rivals after holding out alternate 96-sample segments in both directions at all three timings. These are conditional splits because the list saw the whole waveform.

On 5410501 B4 the three native passes had 15, 18 and 5 errors. Comparing only refined and recovered words produced mixed signs. A third word had zero errors, beat the entire 395-word union in all six splits and matched the existing guarded replacement. On 5411503 B5 the correct word beat every native rival in all six splits, but an extra 21-error word won three. The native veto still blocked the correct change by 0.43233 per thousand. On 5350501 a different 27-error word with both original supports won three splits. Adjacent or separated disputes prevent this fallback on 5350501 and 4806902. B1 on 5420505 lacks two preceding words.

[Noise intervention](reversal548.py) held the two split leaders fixed, trained on even segments and tested odd at center timing. Positive values favor the correct nomination. Only the target word was cleaned, keeping the actual prefix and carrier.

| Archived lock | Clean fit and score | Noisy fit only | Noisy score only | Both noisy | Exact waveform with observed noise |
|---|---:|---:|---:|---:|---:|
| 5350501 B4 | 83.953 | 76.533 | 12.142 | −6.646 | 15.047 |
| 5411503 B5 | 66.164 | 52.018 | 16.498 | −11.381 | 43.393 |

Both observed reversals required noise in both roles under these interventions. Removing the largest adverse score alone left the signs negative. Exact templates are diagnostic only.

## Fresh conditional checks

Freeze fbf6a2d97d4a40cce51fb4844669d9e4fe8faeb7 preceded the new innovations. Use nominal noise on 5481001–04 at 5350501 B4 and 5481005–08 at 5411503 B5. No fixed rival beat truth on the tested center half in eight paired draws under either noise intervention, both together or the exact template. The following analyses reuse those draws and are exploratory.

[Rebuilding the lists](search548.py) produced eight exact full-score nominees with both original supports. The correct word lost 0/48 split comparisons against the fixed pair, 3/48 against the archived union and 9/48 against the rebuilt union. Removing target training increased the last count to 27/48. The six comparisons per draw are correlated. These numbers measure split disagreement, not wrong deliveries or independent trials.

[Exchanging lists](exchange548.py) used each of four same-lock candidate banks on each draw. On 5481005, 5481006 and 5481007 one rival per draw won all three timings in one direction only. Each rival was unique to its own bank. No losses occurred with the other three banks per draw. The 28-error rival had translated support only, the 21-error rival native support only and the one-error rival both. The fixed prefix and shared samples prevent treating these as new independent fades.

[All single-bit neighbors](neighbor548.py) tested 40 alternatives per draw independently of list membership. The only reversal was 5481007, zero-based trellis input 35. Ten Walsh digits changed. The full center score favored truth by 45.81. The weakest margins across timings were −4.674 training even and +44.175 training odd. Candidate search exposes a real split ambiguity here. Discarding rivals that lack both supports would leave this failure.

**Decision.** Zero incremental guarded corrections. No message validation was warranted. Keep the original support, split, refit, native, preamble, prefix, pending, zero-lag, full-word, suffix and natural EOM checks. No suffix training. No production, pool or workflow changes.

## Reproduction

Start with [547 prerequisites and environment](projection547-results.md) at d587f26aa72b6e20debe295e464666045f7ec868. Use code through f07aa8fd4ae97708793bd315bc19af37076a5d1b in tests/wid0_integrity on sindri/dsp-research. Set PYTHONPATH to that absolute directory from the private trace workspace. Use the same synthetic SHORT locks and factor-2 probes, equal-power dual paths, 0.5 Hz spread, 450–2550 Hz passband, SNR in 3 kHz. Locks 5350501 and 5410501 use −3 dB, 1 ms, +75 Hz and +20 ppm. Locks 5411503 and 4806902 use 2 ms with the same other settings. Null prefix 5411502 uses 2 ms, −75 Hz and −20 ppm. Lock 5420505 uses −5 dB, 2 ms, +75 Hz and +20 ppm. The 547 stress draws use +2 dB additional noise. The 548 draws use nominal noise. The null uses only stress noise after an existing synthetic prefix. Retain original sampling, no reacquisition. Linux x86_64 Xeon Platinum 8573C, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, inherited GCC 14.2.0 C++17 -O2 -static -pthread -ffp-contract=off.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in prune verify cross driver guard rival reversal search exchange neighbor
do
    python -m "${step}548"
done
```

C-locale SHA256 of the sha256sum output for *548.py is 94b3ea4e3f8436befb924562eeb7964b4c53067334382c345088cdd2d5ed4442. Printed process CPU for the four guard comparisons totaled 7.24 seconds excluding fixture preparation. This is diagnostic work, not a receiver cost estimate. Keep raw grids and logs private.

## Next test and pool priority

Investigate why input 35 on 5481007 loses the even-trained split. Reconstruct all ten changed digits at center, early and late timing. Decompose the margin into local signal distance, gain error and scoring noise using exact synthetic replay and the frozen history predictor. Check 5481005, 5481006 and 5481008 with the same flip regardless of list membership. Compare original whitening with covariance restricted to the actual scored samples. Test whether an observable, label-free prediction of the sign survives both directions, refits and the original control and null before new held-out draws. Never weaken the split requirement.

The [controller summary](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [cell report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) remain unchanged. Summing the published weak dual rows confirms 20,720 pairs, 108 gains and one exact loss to wrong. The controller reports 709 accepted tasks per architecture and 59 unexplained disagreements in 144 shared cases. Private exports were unavailable. Check both digests and the bridge first with pool_gate.py when available. Keep L rejected.

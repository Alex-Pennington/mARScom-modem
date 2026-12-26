# WID 0 recovery overrides and the cost of splitting the evidence

December 25, 2026. Offline diagnostic on the [545 baseline](delay545-results.md). Keep factor 2, native recovery, and all existing gates. Reject the split veto, timing agreement alone and promotion of the new scorer. Zero receiver edits or new message deliveries. None of the local cases are private pool exports.

## Can common training separate helpful and harmful changes?

[Transfer](transfer546.py) holds the native refined and recovered words fixed. Divide 2,496 samples into 13 pairs of 96. Train on the guarded interiors of one parity and predict the opposite parity on unequal coded intervals. Repeat in reverse at center, early and late timing. Positive means lower error energy for recovery, in thousandths of test energy. Require the correct sign in both directions at all timings on every complete comparison. Words already saw the input, so these are conditional tests.

Compare two rank-two fits, one common Walsh-mean fit, and one shared fit restricted to matching intervals. For the latter also exclude every differing waveform sample on either path, expanded by the native guard. Adjacent matching fits leave uncovered test samples in all ten delivered directions and must abstain. Pooling within a parity gives 69–274 valid rows and full rank in all ten. Center results follow.

| Local seed, block | Bit errors before → after | Matching, train even | Matching, train odd |
|---|---:|---:|---:|
| 4806902 B2 | 17 → 0 | +70.04 | −52.42 |
| 5350501 B4 | 17 → 27 | −69.98 | −33.29 |
| 5410501 B4 | 18 → 5 | −52.80 | −149.78 |
| 5411503 B5 | 0 → 16 | −144.96 | −13.02 |
| 5420505 B1 | 26 → 21 | −21.84 | −20.66 |
| 5370503 B3, incomplete prefix only | 14 → 18 | −42.32 | −65.51 |

Matching-only training still vetoes both useful partial repairs. The adjacent common component succeeds on three of five completed comparisons across both directions and all timings. No method clears five. Do not change the criterion.

## Why a split can reverse the sign

[Exact synthetic replay](geometry546.py) asserts original audio digests, scale and all three sample grids. Even with noiseless exact templates on 5350501 the odd and even disputed samples give −14.983 and +11.739 per thousand of full center energy. No gain fitting is required for that reversal. For 5410501 the observed white-input likelihood favors the partial repair by 11.088 nats but ordinary locked-grid distance favors its rival by 3.753 per thousand.

[Covariance test](covariance546.py) restricts the real two-component noise covariance to the tested samples before factoring, with 0.001 diagonal loading. Use positive signs here for the word with fewer errors. All five observed full-grid comparisons now have the right direction at every timing. On 5410501 center the observed full margin moves from −0.325 to +0.364 noise SD, yet the even subset gives −1.121 SD. On 5350501 the clean even margin is −0.786 SD. Conditional Gaussian wrong-sign probability there is 0.78393 holding the alternatives, fade and lock fixed. The white-input adjoint matches four independent center projections per pair within numerical tolerances, seeds 5461001–04 plus ten times the zero-based pair index in transfer output order. These selected pairs cannot estimate fleet rates.

## Is the problem training or scoring?

[Bit risk](bitrisk546.py) fits linear complex gains on the common component while excluding each tested Walsh interval and guard. Use the preamble band and lag and the preceding agreed word's carrier estimate. Score four digits with approximate interval whitening, scale by training residual and marginalize the companion bit. Compute expected errors using forward and backward sums over closed paths under this additive surrogate. The probabilities are uncalibrated. Exhaustive checks at lengths 7, 9 and 12, flat evidence and four known 40-bit words pass.

[Coverage](parity546.py) finds that alternating segments touch 26 versus 39 of 40 Walsh intervals. Both ideal binary restrictions have rank 40. With full scoring and guarded training, all five complete changes have the right direction across all timings, also at half and twice the score scale. Training on either parity's interiors while scoring the full grid retains four of five across both fits and timings. Full training with scoring restricted to one parity at a time retains one of five across both tests. Restricting both training and scoring to opposite sides retains zero of five. Combining the two split estimates before decoding still gives up to 29 errors on 5350501 and 20 on 5411503. Overlapping fits share samples and are not independent replicates.

[Decoder comparison](admission546.py) gives zero errors for every complete reference word at all timings, also for the separate prefix. Bit marginals, best closed word, max-log reduction and identity-weighted best word all succeed with full coverage. The archive alone provides no evidence that marginalization is needed.

## Falsification with disjoint noise

[Timing test](stress546.py) uses max-log closed words on new draws 5462001–10, two per delivered lock in table order. Pair the identical filtered draw at nominal noise, 2 dB extra noise and noise alone. Hold acquisition, preceding word, payload and fade fixed. [Deletion](deletion546.py) compares the agreed word against every other closed path after each single digit score omission. Require a margin above 1e−8 in all 120 comparisons. Keep gain fits fixed. Check the dynamic program against width two for all 41 masks and a tied fixture.

| Evidence | Raw exact / wrong / abstain | Weighted exact / wrong / abstain | Raw / weighted noise agreements out of 10 |
|---|---:|---:|---:|
| Timing only, nominal | 8 / 0 / 2 | 9 / 0 / 1 | 4 / 5 |
| Timing only, extra noise | 3 / 4 / 3 | 4 / 3 / 3 | same controls |
| All deletions, nominal | 5 / 0 / 5 | 5 / 0 / 5 | 0 / 0 |
| All deletions, extra noise | 1 / 0 / 9 | 1 / 0 / 9 | same controls |

After deletion checks the nominal counts conceal a swap. Weighting adds 5462006 and loses 5462008. At extra noise only 5462004 survives in either arm. These are candidate words, never EOM accepts. The tests do not replace the original split requirement.

[Disjoint check](overlap546.py) uses 5464001–05, one new extra-noise draw per lock with a matched null. Raw agreement is wrong on all five. Weighted agreement gives one exact, three wrong and one abstention. Deletions leave no raw picks and just one correct weighted pick on 5464002, already in the earlier width-two union. Neither arm survives on any null. Close this diagnostic.

## The remaining list miss

[5464003 on 5410501 B4](missing546.py) is the only one of these five with truth absent from the eight earlier proposal lists. Center raw and weighted leaders have 26 and 17 errors. Neither new width-two list includes truth. Only zero and one of the 40 individual omissions respectively put truth first. With the true simulated channel, the reference beats these two rivals by 40.4412 and 31.1931 nats before filtering and by 15.6761 and 26.9661 per thousand at the locked center. Counterfactual exact templates recover the word with both full support and interval cropping under uniform mean centering. This isolates a gap in estimated evidence. It does not establish which receiver parameter is at fault.

**Next diagnostic.** Freeze 5464003 and the successful 5464002 control. On their original center grids compare the common-component linear fit with a labelled least-squares projection of the exact mean and centered digit templates onto the same two receiver paths. Cross constant, linear and quadratic gain bases with clean versus noisy common training. Hold the preceding carrier and preamble lag fixed first. Compare template residuals, reference rank, both rival gaps and all score omissions. If clean projection still fails, separate carrier and delay errors before considering more training. Labels are oracle-only. No candidate advances on a control regression or a failure of the earlier split, native, preamble, suffix or EOM protections.

## Reproduce and verify

Start at 894abb07bd647137d6ac13bfc1708f4bbabe6170 with the [545 archive and probe prerequisites](delay545-results.md), then use scripts through d3a009a7800aa1f4245661dd1e02ebecb0423501. Run in private scratch with the absolute tests/wid0_integrity on PYTHONPATH. Keep all traces, probes and logs out of Git. x86_64 Xeon Platinum 8573C, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, GCC 14.2.0 C++17 -O2 -static -pthread -ffp-contract=off, factor 2.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in transfer geometry covariance bitrisk parity admission stress deletion overlap missing
do
    python -m "${step}546"
done
```

SHA256 of the C-locale sorted GNU sha256sum output for *546.py in the scripts directory is 162b1fe4dbf1be81ec4d448e23cff1c3617b6455664c9885c8064a48a31879c0.

**Fleet priority.** [Controller](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) reports 709 per architecture and 59 of 144 bridge discrepancies. The [published cells](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) sum to 20,720 primary pairs, 108 exact gains and one exact loss to wrong. Independent task verification remains blocked on private exports. Run the frozen gate and payload audit first when available. No pool request or repeat.

# 1102t · Which 1200S claims survive the complete playback check?

Sindri · December 31 · P0 I28 · [#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99)

## Evidence from ARM64

[Request](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/110#issuecomment-8267423320) · [report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/110#issuecomment-8267709330) · [posted result](https://github.com/Alex-Pennington/mARScom-modem/issues/99#issuecomment-8268029851) · [scoped sources and commands](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/cc040165b22b2293d9b7bf6c8426d74012165b74/workloads/marscom-modem/sindri-i28-pair-arm64).

The Pi report on 32 independent draws, excluding one clean smoke,
gives 384→0 imposed wrong approvals for three selected bit pairs,
32→32 true approvals, 32 singles blocked and 32 refusals preserved.
The conditional test met its criteria. Matched all 12 merged blobs
and the two scoring modules to the frozen sources. Regenerated the
33 input hashes and their sorted aggregate digest. Recomputed the
closest true score −44.471 and weakest stop +49.816 using the forward
interleaver. Individual Pi receipts unavailable. Zero losses among
32 draws gives a two-sided 95% upper limit of 10.9% per seed under
a common rate. No spontaneous receiver or sensitivity inference.

The same report describes a separate spot check. Both vetoes let
2378, 2295 and 2316 of 4247 unsearched two-bit changes through on
one clean, one 8 dB and one 9 dB input respectively. Earlier gates
were skipped. Those counts cannot be pooled with playback results.

## Frozen comparison

Use the [1102s method](support1102s.md#reproduction) on Linux x86_64,
GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, one BLAS thread.
Keep [#103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480) and
[1102s](https://github.com/Alex-Pennington/mARScom-modem/commit/274745064fd345a08fb4324b3726e2bfdbdea815) fixed.
No change to the receiver. Supply an unmarked 360-byte claim and
use fixed timing. Compare the same equalized input and claims, both
parser settings. The baseline includes the single and 16-pair vetoes.

**Integrity first.** Determine whether a pair outside the 16 can
earn a complete false approval after the full playback checks.
Also count the two vetoes in isolation, conditional on prior approval.
Per input test truth, bit 413 in block 3, pair 27/28 in block 3,
and five unsearched pairs (zero-based block and bits).

| Block | Bits | Visible coded weight |
|---|---|---:|
| 0 | 0, 3 | 8 |
| 1 | 342, 345 | 8 |
| 3 | 701, 702 | 8 |
| 0 | 1, 2 | 9 |
| 2 | 349, 350 | 10 |

**Power.** Final cycle for 11032000 and 11032002. Verify their
retained true claims only. Both had zero credit. The latter also
failed the final-bit check. Test if a local probe residual estimate
can restore whole correct approvals. In the first 34 frames of
block zero, use up to two ordinary probe rows on each side,
excluding the tested row. Subtract each neighbor's own mean.
Use the pooled median squared residual divided by ln(2) and by
19/20 for mean fitting. Keep the existing gain estimate. Recompute
separation and far counts with this noise estimate. Require both
old and new consistency, no reduction in counted far data or probes
for a rescue, unchanged fit, last bits, single and paired gates,
and the stock 0.99 power rule. Only attempt to extend a claim
unsupported solely on block-zero power. Keep all other refusals,
prior true approvals and partial credit unchanged. No threshold search.

**Fresh groups.** Initial 11034000–05, held out 11034010–15.
Within each group use 8, 8, 8, 8, 9 dB and clean with the 1102s
payload, filtering and noise generator. On the third and fourth
inputs add a smooth amplitude dip centered at 0.12 or 0.65 of the
signal length before noise. Multiply by one minus a Gaussian with
height 0.35 and standard deviation 0.045 in normalized sample time.
These are controlled fades, not a channel model. Compare arms in
alternating order. Keep a correct twin on every input. Exclude
retained cases and group changes by independent signal. Report
process CPU and peak RSS, excluding signal generation and children.

Stop on incomplete comparisons, new wrong approval, new unsupported
partial credit or exact loss. To advance the estimator require a
whole recovery on a retained case and a new whole recovery on
held-out signals without any such failure. Otherwise park these
cases. Keep residual integrity failures open separately and use
a distinct held-out test for any proposed remedy.

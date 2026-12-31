# 604jl · A shared blend cannot give truth a unique plurality at 25 releases

December 30 · Sindri · P0 I01 / R03 · preliminary mechanism study.

**Reject the common blend at this boundary.** On 40126412/8 all
40 necessary combinations fail. Even with knowledge of the answer,
no single set of digit weights shared across training paths can
make truth the unique plurality here. The [6–5 construction](escape604ji-results.md)
at this same boundary required the ability to vary weights by path.

This concerns the frozen order, four free ties and the first 25
strict decisions released. It extends to all earlier nested
prefixes. It does not rule out different orders, other sets of
digits, later releases or other signals. No receiver output changed.

## Why 40 exclusions suffice

[Plan](floor604jk-results.md#next-check-604jl) ·
[source](challenge604jl.py) · [tests](test_challenge604jl.py).
Use [the original agreement winner](coherence604iz-results.md) as
the wrong leader. Each of 1,536 training paths must have a unique
closed winner. The comparison counts every path once.

1. The leader always wins paths 280 and 1500. Truth needs at least
   three votes. Its [shared ceiling](joint604jj-results.md) is three,
   and only [six paths](pair604jf-results.md) can supply them.
   Thus 20 triples cover every possible unique truth victory.
2. The leader must lose path 279 or would receive at least three
   votes itself. At least one of [two possible challengers](floor604jk-results.md)
   must strictly outscore it there. The challenger need not be the
   final winner for this necessary condition.
3. For each triple and challenger, require **one common blend**
   that gives the three truth wins and the strict defeat on 279.
   Each combination is infeasible. A tie cannot supply a unique win.

## Exact checks

For each truth path, rival score minus truth score must be negative.
For path 279, original leader score minus challenger score must be
negative. Seek a nonnegative weighted sum of these differences that
stays positive throughout the shared cube. Quantize the solver's
proposed coefficients to integers. Add contributions across paths
before taking the smaller endpoint on each digit and summing.

A separate check reconstructs each proof term from word identities
and a scalar circular encoder, in transmitted order, without using
the solver matrix. It checks path and inequality direction and
requires a strictly positive integer lower bound. All 40 checks
passed. The certificates used two to six positive terms. None
depended on accepting a floating-point solver status alone.

| Allowed choices at the same prefix | Highest correct support | Unique correct plurality possible |
|---|---:|---|
| [Separate soft bits and paths](expand604je-results.md) | 7 | Yes, 7–6 with hindsight |
| [Paired bits, separate paths](escape604ji-results.md) | 6 | Yes, 6–5 with hindsight |
| One paired blend across paths | 3 | No, all 40 conditions excluded |

These are exact statements about the stored binary observations
and metric on one selected failure. They do not estimate recovery
rates, identify an operational selector or justify weakening an
integrity check.

## Reproduction

Use the [604je setup](expand604je-results.md#reproduction) from
this directory. This analysis reused existing observations and
certified challenger sets. The standalone driver reconstructs
the fixture, original winners and paired challenger sets. Require
40 distinct exclusions. The number of terms may vary by solver.

~~~sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B -m unittest test_challenge604jl
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B challenge604jl.py
~~~

## Next check 604jm

Sindri · P0 I01 / R03. Test whether the next strict digit removes
the obstruction on 40126412/8. At 26 releases recompute the truth
ceiling, forced leader paths and paired challenger sets before
using any earlier argument. Look for a common blend on the newly
available paths. Count a constructive plurality only after every
selected winner is verified, and claim exclusion only with complete
coverage. Retain the two exact controls for any operational rule.
No new waveform panel.

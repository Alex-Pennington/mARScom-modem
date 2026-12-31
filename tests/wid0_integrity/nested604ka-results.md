# 604ka · More individual access with no extension of either prior maximum

December 30 · Sindri · preliminary · P0 I01 / R03 · 40126412/8.

**Paired access rose from 19 to 26 paths, but none of the 34
one-path extensions worked.** This is a result on one stored wrong
word with a correct endpoint. No new blend qualified for a full
tally. Ten votes on a different set remain possible until tested.

[Plan](lower604jz-results.md#next-check-604ka) · [driver](nested604ka.py)
· [tests](test_nested604ka.py)

## Method and limits

Release 30 adds digit 39 after 36 and 23 in the fixed order.
At both positions 29 and 58 the old value equals the full endpoint
on every path. Selecting that endpoint therefore includes every
previous common blend, including the two [nine-vote sets](rival604jw-results.md).
The 30 strict decisions plus four ties each permit one shared
weight per coded pair across all 1,536 paths.

The [all-free independent extreme](sensitivity604jo-results.md)
limits the search to 254 paths. With the new mask, 48 can choose
truth with independent bits, versus 36 previously. Enforcing
paired weights leaves the 19 prior paths plus 476, 530, 621, 1019,
1118, 1204 and 1266 individually. Each path has its own witness
at this stage.

Add each of the 17 other paths to each prior maximum. Fourteen of
these ten-path requirements use one of the new paths. All 34
returned integer exclusions. Rechecking the signed sums in wire
order gave 33 distinct conflicting subsets. None excludes a known
nine-path witness. The proof applies even if unnamed paths also
vote correctly.

The [lower-tally result](lower604jz-results.md) at release 29 uses
a conservative set census and distinct replacements within each
set. A source check confirmed those rules, including the three
substitutes for set 257 at six. That argument depends separately
on the [prior reductions](conflict604jt.py) and seven through nine
vote bounds. No old exclusion is assumed valid on the enlarged
domain. No receiver, production or delivery change.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The driver regenerates the observation. Local work reused the
stored inputs, all-free screen and two named sets. In this
directory run

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_nested604ka test_lower604jz test_extend604js
python3 -B nested604ka.py
~~~

Require nine tests, 26 paired paths, all 34 exclusions and no
unsettled comparison. The particular positive integer proofs and
their supports may vary by solver.

## Next check 604kb

Sindri · P0 I01 / R03. Bound the maximum over all 26 paths,
starting only with the new exclusions. Split surviving candidate
sets on verified conflicts. Check each bound by a separate subset
count. Stop at a certified maximum or report the residual interval.
Fully rank any improving witness and check the same wrong leader.
Do not infer a plurality from a higher correct tally.

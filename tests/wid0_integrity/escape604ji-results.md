# 604ji · A correct plurality is possible with one blend per digit and path

December 30 · Sindri · P0 I01 / R03 · preliminary access bound.

**With hindsight the correct word can win 6–5 at 25 strict
releases on 40126412/8.** All 1,536 paths have a verified unique
winner. The same blend applies to both bits of each transmitted
digit, but different training paths can still use different
blends. The [24-release exclusion](prefix604jb-results.md)
holds even with independent bits. Thus 25 is the first feasible
prefix in this order under paired bits as well.

This is a statement about choices available when the answer is
known. A six-vote plurality among 1,536 dependent paths gives no
evidence of reliable message recovery. The receiver still returns
the same 17-bit error. No new payload or production change.

## Exiting the four-word subset

[Plan](displace604jh-results.md#next-check-604ji) ·
[implementation](escape604ji.py) · [tests](test_escape604ji.py).
The prior [31 paths](displace604jh-results.md) could reach only
four words among the sampled choices. At most 20 votes fit.
For each path, disfavor the original winner on every free bit
independently. A potential unique outside winner must strictly
beat it there because each term in their difference is either
zero or twice a signed observation. The extreme is a bound only.

Enumerate closed words strictly above the original winner at
this extreme by bounding the best remaining score for each
closing state. All 31 enumerations completed below the cap of
4,096. Of 816 path and word pairs, 790 lie outside the group.
Test those in descending score order, stopping at the first
verified exit for each path. Require an exact integer witness
for the [shared blend](cube604it-results.md) or an exclusion
checked against every allowed blend.

| Outcome | Paths | Evidence |
|---|---:|---|
| Unique outside winner | 27 | Verified paired blends, one per path |
| No strict outranker | 3 | Training indices 280, 520 and 1500 |
| All outside candidates excluded | 1 | On 1361 each of 19 candidates has a strict blocking rival |
| Unresolved or truncated | 0 | No incomplete enumeration used as an exclusion |

## Joint verification

Add the 27 choices to the same graph and reserve the [six correct
witnesses](pair604jf-results.md). The matching uses 21 additional
choices and assigns all 1,530 other paths to 640 different wrong
words. No word receives more than five. A different legal matching
may use a different number of the new choices or distinct words.
The tested condition is coverage and capacity.

Verify paired binary choices against the original views. For
fractional choices construct the integer scores from shared
coefficients, with both endpoints identical on frozen coordinates.
Check every selected word with the suffix search. Because that
search shares branch definitions with the original vote driver,
also check all 1,536 winners with the [separate Python integer
trellis](interval604io.py) and [encoder](reach604iu.py). Require
agreement on the winner, exact score against the encoder and
unique maximum for each path.

## Reproduction

This check reused stored pairs and earlier proposal lists. For
a clean reconstruction use the [604je setup](expand604je-results.md#reproduction).
The driver rebuilds one fixture and includes the second integer
check, which can take several minutes.

~~~sh
python3 -B -m unittest test_escape604ji
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B escape604ji.py
~~~

## Next check 604jj

Sindri · P0 I01 / R03. Require one blend per digit shared across
all paths, still at the 25-release boundary. Test whether the six
truth witnesses can coexist. Start with all six. On conflict,
find the maximum simultaneous truth count by checking smaller
subsets. Verify positive weights by closed trellis and negatives
by exact joint inequalities. Compare to the two forced wrong
votes. A joint truth witness alone does not prove a plurality.

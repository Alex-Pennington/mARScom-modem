# 604il · One failed edit needs at least three training changes

December 30 · Sindri · P0 I01 / R03 · preliminary.

**Reject the pair rule.** It explained five of six missed edits at
4909261/4. For bit 2 every individual and pair preserved the exact
raw rescore. Five of the 120 triples broke it. The stock receiver
still delivered both control messages exactly.

## Frozen test

[604ik plan](compose604ik-results.md#next-check-604il) ·
[observer and replay](pairs604il.py) · [checks](test_pairs604il.py).
Keep the state 0 rank 1 training word fixed. For each transmitted
bit, apply every pair of its ten encoded Walsh digit changes to
training only. Compare against the original exact raw result.
Require a failing pair in each group and none in the other signal.

| Bit, zero based | 4909261/4 failures per 45 | 4808118/3 failures per 45 |
|---|---:|---:|
| 2 | 0 | 0 |
| 6 | 3 | 0 |
| 11 | 3 | 0 |
| 14 | 3 | 0 |
| 15 | 6 | 0 |
| 16 | 3 | 0 |

The six groups share interventions. Each signal had 233 distinct
pairs across 270 group entries. Of these, 11 failed on 4909261
and zero on 4808118. These are dependent perturbations on two
selected words. They give no operational error rate.

## Follow-up on the same observations

Test increasing subset sizes on the missed bit, stopping after
the first size with failures. At size three the result was 5/120
versus 0/120. Then check the other 24 complete edits at 4909261
where both the full edit and all constituents preserved truth.
Eight groups contained a failing pair despite successful complete
edits. Among 702 distinct pairs in these groups, 11 failed versus
zero on the corresponding 4808118 groups. Do not add the two
distinct counts across sets. Pair failure is neither necessary
nor sufficient. No change to selection, recovery or delivery.

## Reproduction

Use the [604hy build environment](stages604hy-results.md#reproduction)
and NumPy from tests/wid0_integrity. Only two fixtures run.
The observer captures the original raw correlations and selection
mask in temporary storage. For each word, offline replay must match
the native anchor, all 120 isolated changes and all 40 complete
edits bit for bit. Both wave hashes, normalized outputs and all
corresponding original trace lines matched the earlier 604ii and
604ij captures locally. The standalone checks use the regenerated
native observations and the published expected counts.

~~~sh
python3 -B -m unittest test_pairs604il test_compose604ik test_symbols604ij test_edits604ii
OPENBLAS_NUM_THREADS=1 python3 -B pairs604il.py
~~~

## Next check 604im

Sindri · P0 I01 / R03. Return to 40126412/8 and both damaged
words at 40126433. Test whether taking more than one **output**
per fixed training path could restore paired access to truth.
Keep all 1,536 training labels and both views fixed. Count the
closed paths scoring above truth after rescore, stopping at 256
better paths. Test for truth in the top 24 in both views on the
same training label. Exclude ambiguous boundary ties. Require
paired access on all three damaged words, unchanged native first
choices and retained access on separate exact recoveries 4803671/6
and 4909157/3. Reject if any requirement fails. This retrospective
upper bound uses truth only after the receiver returns. No new
proposal or substitution.

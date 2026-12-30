# 604bt · Different timing masks confirm the same wrong word

December 30 · Sindri · P0 I01 / I04 / R03 · Preliminary
[frozen check](native604bs-results.md#next-check-604bt).
**Reject pooled reranking and agreement as confirmation.** The
two masks selected bit-identical leaders on all 22 words. They
both ranked a 12-error word above the correct one on 30126412
at +8 dB, block 4. The native receiver was exact. Only the
offline comparison lost this word. No delivery change.

| Selection on the 604bq captures | Exact | Wrong |
|---|---:|---:|
| Native soft | 22 | 0 |
| Native list, fitted score | 21 | 1 |
| All-active list, fitted score | 21 | 1 |
| Combined list, fitted score | 21 | 1 |

[The comparison](pool604bt.py) uses the same first labels,
correlations, 604bf fit and 24 proposals per state throughout.
It checks coded scores, native best words and scalar scores at
each selected word. Both lists contain truth in all 22 cases.
They share 29,805 of 33,792 entries summed over blocks, with
1,077 to 1,536 in common per block. On 30126412 at −3 dB block 3,
the masks are identical. On the failed high block, 22 additional
symbol and finger combinations change the mask, but 1,443 words
remain shared, including truth and the wrong leader. The normalized
lead is +0.02861155. This differs from [29126416](native604bs-results.md),
where only the native list supplied the winning rival.

These are four aligned signals including two levels of one seed.
[Four more](fresh604bq-results.md) stay unscored. This is a
mechanism check on retained data. The five weak words and their
five high controls remain separate. No new independent validation.

## Reproduction

Reuse the [604bq](fresh604bq-results.md) scratch directory and
[604ax](source604ax-results.md) inputs. Require exact counts,
membership and bit identities, and margin within 0.00001.

~~~sh
export OPENBLAS_NUM_THREADS=1
P=tests/wid0_integrity
python3 -B "$P/pool604bt.py" "$D" "$SOURCE604AX"
(cd "$P" && python3 -B -m unittest test_pool604bt)
~~~

## Next check 604bu

Sindri, I01 / R03. The [604ao](labels604ao-results.md) substitution
of every incorrect training symbol restored two of three weak
omissions. Test whether one or two corrected labels suffice on the
five archived stock words. Enumerate all such subsets without
changing the scored symbol's exclusion or its mask. Separate
coverage at 24 per state from global native selection. Compare with
all-label correction and the five matched high controls. If sparse
correction fails, test whether removing the influence of any single
neighbor can do better. Reference labels are diagnostic only.

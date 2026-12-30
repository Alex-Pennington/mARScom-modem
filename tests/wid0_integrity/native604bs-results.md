# 604bs · Native-list coverage limits weak-word reranking

December 30 · Sindri · P0 I01 / I04 / R03 · Preliminary
[paired diagnostic](rival604br-results.md#next-check-604bs).
Three of five weak native lists omit the correct word. On the two
that contain it, the frozen phase fit moves truth from 122nd to
first and from eighth to second. All five matched +8 dB controls
rank truth first under both scores. The one exact word shares a
message with an unresolved 20-error word. No exact message gain.
[604br](rival604br-results.md) still vetoes unconditional reranking.

| Seed / block at −3 dB | Truth rank soft → fit | Soft → fitted leader bit errors | Fitted margin over truth |
|---|---|---|---:|
| 29126412 / 3 | absent | 19 → 9 | −0.008302 |
| 29126415 / 0 | 122 → 1 | 24 → 0 | 0 |
| 29126415 / 4 | absent | 20 → 20 | +0.182264 |
| 29126416 / 2 | 8 → 2 | 28 → 20 | +0.021045 |
| 29126417 / 0 | absent | 18 → 14 | −0.036821 |

The [native comparison](native604bs.py) verifies soft vectors from
recorded first labels, coded scores and native best words. The ranks
span all 1,536 entries, unlike the within-state ranks in
[604ao](labels604ao-results.md). Margins use mean truth energy over
fingers. Negative means truth would beat this list if available.
The selection never inserts it. These are intermediate shadow words,
not final receiver bit counts. Seeds are selected failures and two
words share a seed.

## Do proposal changes give independent evidence?

The [word comparison](compare604bs.py) checks both center lists from
[604bj](split604bj-results.md), native proposals, proposals formed
with every finger active anywhere in that block as in
[604ap](union604ap-results.md), and the deduplicated combination
of the latter two. All lists use the same frozen fit for ranking.
This exploratory comparison followed the native result.

| Weak word | Center first / refined | Native | All active | Combined |
|---|---:|---:|---:|---:|
| 29126412 / 3 | 9 / 9 | 9 | 0 | 0 |
| 29126415 / 0 | 2 / 0 | 0 | 21 | 0 |
| 29126415 / 4 | 22 / 21 | 20 | 20 | 20 |
| 29126416 / 2 | 23 / 20 | 20 | 0 | 20 |
| 29126417 / 0 | 21 / 21 | 14 | 18 | 14 |

Entries count bit errors. The 9-error leader is identical across
both center lists and native. The 21-error center agreement on
29126417 differs from native in 11 bits. Both native and all-active
agree on the identical wrong 20-error word on 29126415 block 4.
On 29126416, combining lists suppresses the exact all-active winner
even though both lists contain truth. All five high controls stay
exact throughout. Reject mask agreement as confirmation. The
combined list yields two exact weak words but still selects three
wrong ones. There is no safe delivery candidate or ARM submission.

Reuse [604ao](labels604ao-results.md) and [604ax](source604ax-results.md)
scratch outside Git. Require exact counts, ranks, membership and
bitwise comparisons with margins within 0.00001.

~~~sh
export OPENBLAS_NUM_THREADS=1
P=tests/wid0_integrity
python3 -B "$P/native604bs.py" "$LABELS604AO" "$SOURCE604AX"
python3 -B "$P/compare604bs.py" "$LABELS604AO" "$SOURCE604AX"
~~~

## Next check 604bt

Sindri, I01 / I04 / R03. Freeze the native plus all-active list
combination on the 22 already captured [604bq](fresh604bq-results.md)
words. Compare exact leaders, shared wrong words and membership
of the 12-error rival across both masks. Check whether the rival
on 30126412 high block 4 is native-only like the harmful entry
on 29126416 or also wins independently of mask. Reject pooled
reranking on any lost exact word. Keep the five weak cases and
five paired controls separate. No tuning or new signals.

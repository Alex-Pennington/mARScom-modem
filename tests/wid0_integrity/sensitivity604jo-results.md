# 604jo · Which remaining digit changes access to the correct word?

December 30 · Sindri · P0 I01 / R03 · preliminary, one selected
word on the stored 40126412/8 observation.

[Plan](frontier604jn-results.md#next-check-604jo) ·
[code](sensitivity604jo.py) · [tests](test_sensitivity604jo.py).

## Independent one-digit changes

Start at 604jn with 27 strict decisions and four ties free. In each
row release **only** the indicated extra digit. Only the first row
extends the frozen order. The others measure sensitivity. Counts
are over the same 1,536 paths. Each of the last four columns counts
distinct words able to beat the original wrong leader on that path
under some paired weights. Different paths may require different
weights. An unchanged count need not mean the same words.

| Digit | Independent bits | Paired bits | 279 | 280 | 1500 | 366 |
|---|---:|---:|---:|---:|---:|---:|
| Prior | 11 | 7 | 4 | 4 | 2 | 1 |
| 36 | 18 | 9 | 4 | 5 | 5 | 1 |
| 23 | 22 | 12 | 4 | 4 | 2 | 1 |
| 39 | 16 | 11 | 7 | 26 | 2 | 1 |
| 34 | 11 | 7 | 7 | 9 | 3 | 1 |
| 24 | 12 | 7 | 9 | 12 | 6 | 2 |
| 17 | 18 | 9 | 5 | 7 | 4 | 4 |
| 35 | 21 | 12 | 4 | 4 | 2 | 1 |
| 32 | 11 | 7 | 4 | 5 | 2 | 1 |
| 28 | 15 | 8 | 6 | 4 | 2 | 3 |

Use the independent-bit upper bound from [604iu](reach604iu-results.md).
Only 254 paths can select truth even when every coordinate is free.
Every restricted favorable extreme is dominated by that all-free
extreme in each coordinate signed toward truth. A rival strictly
ahead there cannot fall behind on the restricted set. Recheck those
254 paths per digit, require unique extreme winners, then verify
each paired witness or integer exclusion. Rebuild strict challenger
lists with the [604jm procedure](release604jm-results.md).

Six additions expand individual paired access. The biggest changes
are digits 23 and 35, both from seven to twelve, even though neither
changes the four challenger counts. Counting alternatives on the
wrong paths alone would miss both.

## A shared blend after digit 36

**Six paths can now vote correctly together, up from three. No
tested maximum won the vote.** After adding digit 36 the nine
individually feasible paths are 125, 253, 407, 547, 644, 873, 974,
1049 and 1315. The new paths are 873 and 1049. Reuse the
[integer proof and trellis check](joint604jj.py). An infeasible
subset rules out every superset. Every other subset tested below
requires either a certified exclusion or a shared blend giving
unique correct winners on all its specified paths.

| Subset size | Tested after pruning | Feasible |
|---|---:|---:|
| 2 | 36 | 33 |
| 3 | 65 | 62 |
| 4 | 63 | 63 |
| 5 | 33 | 33 |
| 6 | 7 | 7 |
| 7 | 0 | 0 |

No seven paths contain only feasible six-path subsets. This
bounds the correct vote count without optimizing rival support.
For each of the seven maximum sets, take one solver witness,
compute the unique winner on **every** path and cross-check
each winner with the separate rank implementation. In sorted
order of the six path indices the counts were as follows.

| Correct | Original wrong leader | Largest rival | Original leader votes retained on the four watched paths |
|---:|---:|---:|---:|
| 6 | 104 | 366 | 4 |
| 6 | 76 | 357 | 4 |
| 6 | 70 | 344 | 4 |
| 6 | 80 | 334 | 4 |
| 6 | 103 | 408 | 4 |
| 6 | 79 | 336 | 4 |
| 6 | 53 | 274 | 4 |

All seven examples use the raw endpoint at digit 36. The other
weights depend on the correct word. A different point for the same
six paths could yield a different rival distribution. Neither the
observed large rivals nor the four retained votes prove impossibility
at this release. A smaller correct tally might also win uniquely.

## Paired test of digit 36 alone

Keep [604iz agreement](coherence604iz-results.md) on all other
digits and force raw at 36. On 40126412/8 no path changed to truth.
The same 28-bit-error leader grew from 175 to 229 votes. On the
separate 40126433/5 input two paths lost truth and none gained it
(72 to 70). The same wrong leader fell from 298 to 289. Reject
this single override. **No word leader changed.** These two path
losses are internal votes and imply no additional wrong delivery.

On 40126433/2 and the disjoint exact controls 4803671/6 and
4909157/3, agreement already used raw. Identical inputs retained
1,105, 1,136 and 658 correct votes. These are unchanged controls,
not evidence for safety on new signals where the override fires.
The five word checks reuse previously selected signals. No population
rate, new waveform, receiver change or ARM candidate.

## Reproduction

Use the [604im setup](depth604im-results.md#reproduction) with
Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and g++ 14.2 on Linux
x86_64. From this directory the script rebuilds the four signals
and the exact baseline choices. Here the paired observations,
all-free extrema and prior votes were reused. Only altered controls
needed new scoring. The shared search and full tallies use the
same digit mask. Require all access, subset and control counts above.
Floating point proposals can vary by solver version. Each maximum
example must be certified independently and any different tally
requires inspection before quoting the example counts.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_sensitivity604jo test_frontier604jn test_coherence604iz
python3 -B sensitivity604jo.py
~~~

## Next check 604jp

Sindri · P0 I01 / R03. Keep digit 36 released. For each of the
seven feasible six-path sets intersect its truth constraints with
each strict defeat of the original leader on 279, 280, 1500 and
366. Extend to 288 and 819 if their lists are complete. Require
integer exclusions or verified witnesses. A six-vote veto needs
six unavoidable votes for the same rival. Check smaller truth
counts separately before any blanket rejection. No new signals.

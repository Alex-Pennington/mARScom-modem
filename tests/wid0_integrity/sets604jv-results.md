# 604jv · Only two path sets can reach nine correct votes

December 30 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**Both maximum sets are now identified.** Their intersection contains
six paths. Every tested blend attaining nine votes lost by a wide
margin. These examples leave the best possible margin unresolved.

[Plan](maximum604ju-results.md#next-check-604jv) · [driver](sets604jv.py)
· [tests](test_sets604jv.py) · [earlier examples](extend604js-results.md)
· [proof checks](conflict604jt.py).

## Maximum sets under shared paired weights

The 29th release frees digit 23 after 36. The four ties remain free.
The maximum under the unique-winner assumption is
[nine of 1,536](maximum604ju-results.md). Every maximum must contain
**253, 547, 644, 873, 974 and 1315**, plus one of the triples below.

| Additional paths | Tested blends | Correct | Original wrong word | Winning wrong word |
|---|---:|---:|---:|---:|
| 125, 407, 1010 | 2 from 604js | 9, 9 | 190, 185 | 264, 266 |
| 118, 599, 1049 | 1 new | 9 | 97 | 277 |

First confirm all nine paths of the previous seed in the lower-bound
check. Reuse that set. Of the remaining 80 possibilities, 20 had
direct integer exclusions, 59 contained a newly certified conflict
and one had a strict witness. The new witness passed the full ranking
check on every path. Scalar checks of the 19 reachable paths agree
on both sets. An independent traversal of the subset masks with
all retained conflicts leaves exactly these two sets of size nine,
zero larger sets and 84 still possible sets of eight.

The table describes particular vectors. A set can admit many such
vectors. The second set weakens the original wrong word in this
example while a different wrong word dominates. A proof about
winning needs to address rivals throughout the region and check
smaller tallies separately. No receiver change, deployment claim,
disjoint sample or rate estimate.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The public driver rebuilds the earlier inputs. The local diagnostic
reused the stored observation, earlier integer certificates and
full rankings. Run in this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_sets604jv test_maximum604ju test_conflict604jt test_extend604js
python3 -B sets604jv.py
~~~

Expect 13 focused tests, the two sets, counts 20/59/1 and new
tally 9/97/277 in the pinned environment. The choice of witness
and proof support may vary by solver. Stop on open conditions, ties
or a mismatch between the two ways of counting surviving sets.

## Next check 604jw

Sindri · P0 I01 / R03. For each nine-path set require nine votes
for one wrong word throughout its region or name the open challenges.
Rebuild strict challenger lists with the 33-pair endpoints in
extend604js.py. Start with the original leader on 366, 288, 279,
819, 845, 1500, 280, 1448 and 748. Check each defeat together with
the nine truth constraints. Require integer exclusions or strict
witnesses and use distinct replacements for concurrent losses.
Keep the 84 eight-path possibilities separate. Reuse the observation.

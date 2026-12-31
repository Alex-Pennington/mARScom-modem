# 604jr · A unique correct plurality is impossible through release 28

December 30 · Sindri · P0 I01 / R03 · preliminary, one selected observation.

On **40126412/8**, even a blend chosen with knowledge of the transmitted
word cannot give it strictly more votes than every rival. This covers
one common vector of 40 paired interpolation weights, freeing the
first 28 strict decisions in the frozen order and the four ties.
All 1,536 paths must have unique trellis winners. Earlier nested masks
are included. Different orders, per-path weights, tie handling, other
observations and actual delivery rates remain outside the result.

[Plan](guard604jq-results.md#next-check-604jr) · [driver](small604jr.py)
· [tests](test_small604jr.py) · [first screen and integer checks](guard604jq.py).

## The smaller tallies

[604jo](sensitivity604jo-results.md) bounds the correct tally at six
and supplies every feasible path subset. [604jp](retain604jp-results.md)
and [604jq](guard604jq-results.md) bound the same wrong leader from
below when truth receives six and five votes respectively. For each
smaller tally take that many watched votes in order 366, 288, 279, 819.
Allow any additional correct paths when testing a named subset.

| Correct votes | Feasible sets | First conditions | Excluded | Residual | Replacement checks |
|---:|---:|---:|---:|---:|---:|
| 4 | 63 | 756 | 749 | 7 | 34 |
| 3 | 62 | 496 | 487 | 9 | 47 |
| 2 | 33 | 132 | 117 | 15 | 60 |

For each watched vote ask whether some other word can strictly beat
the original wrong leader while all named paths vote correctly.
The 31 surviving challenges have local witnesses. For each one fix
a path outside the watched and correct sets and exclude **every**
strict defeat of the leader there under that same challenge.
Every exclusion was rechecked by scalar integer arithmetic, including
1,001 reused first proofs and 33 reused replacement proofs.

| Correct votes | Replacement path and number of conditional exclusions |
|---:|---|
| 4 | 845 × 20, 1052 × 14 |
| 3 | 845 × 28, 819 × 4, 296 × 15 |
| 2 | 845 × 32, 819 × 12, 279 × 16 |

Exploration selected these paths. The proof requires all alternatives
on each selected path, independent of search order. Within a truth
set, two different watched votes can never claim the same replacement.
For example on three-path set 52 (zero-based lexicographic order), a
loss on 366 forces retention on 845 and a loss on 288 forces retention
on 296. Both implications remain valid together. A threat need only
beat the leader, even if another word would actually win that path.
The rule requiring unique winners converts no strict defeat into a
retained vote. Thus losses cannot drive this rival below the correct
tally. With zero or one correct vote, some other path already suffices.
No delivery candidate passed or was submitted.

## Reproduction

Use the [604jo prerequisites](sensitivity604jo-results.md#reproduction).
The public driver reconstructs the observation and feasible sets.
The local check reused those observations and sets, then checked the
selected certificates again. Run in this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_small604jr test_guard604jq test_retain604jp test_frontier604jn test_challenge604jl
python3 -B small604jr.py
# 4 756 Counter({845: 20, 1052: 14})
# 3 496 Counter({845: 28, 296: 15, 819: 4})
# 2 132 Counter({845: 32, 279: 16, 819: 12})
~~~

Require all 17 tests, all three rows and zero unresolved conditions.
The split between new and reused certificates can vary by solver.

## Next check 604js

Sindri · P0 I01 / R03. Free digit 23 together with 36 in the next
nested mask. Bound individual access using the same all-free extrema.
Test whether any of the seven feasible six-path sets extends by one
new path. Require verified exclusions or a strict seven-path witness
and a full tally for that witness. A failed extension alone leaves
other seven-path sets open. No new waveform.

# 604jw · The wrong leader keeps at least nine votes at both maxima

December 30 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**No correct outright win with nine votes.** Under the common blend
at release 29, either maximum forces at least nine votes for the
same wrong word. All 1,536 paths must have unique trellis winners.
This addresses the whole region around each maximum, including
blends never sampled. A lower correct tally could still win if
wrong votes were dispersed more widely.

[Plan](sets604jv-results.md#next-check-604jw) · [driver](rival604jw.py)
· [tests](test_rival604jw.py) · [integer checks](guard604jq.py).

## Checking the two sets independently of the earlier exclusions

Source review identified two counts missing from the public checks
and a difference in how the prior exclusions were verified.
[604jt](conflict604jt.py) now requires 653 possible nine-path sets
entering 604ju. [604jv](sets604jv.py) requires 84 possible eight-path
sets before this follow-up. Neither count measures exact attainability.

The 65 excluded extensions from [604js](extend604js.py) passed
the [integer matrix test](joint604jj.py), but their terms were
not retained for the later scalar check. Remove all 65, keeping
only the scalar-checked conflicts. Exhaustively count the remaining
subsets of the same 19 paths.

| Constraints | Eight | Nine | Ten or more |
|---|---:|---:|---:|
| Previous combined result | 84 | 2 | 0 |
| Scalar conflicts alone | 107 | 12 | 0 |
| Scalar plus fresh exclusions | 36 | 2 | 0 |

This leaves 23 extra eight-path sets and ten extra nine-path sets
to check. Try smaller sets first. Thirteen fresh integer exclusions,
with their restricted supports checked again, cover all 33 and
also eliminate 48 of the original 84 eights. Recount without the
65 earlier exclusions. The same two named nine-path sets survive
and both have fully ranked witnesses. The final count is independent
of the 65 decisions given the 19-path access list, the stored
observations and the verified lower bound. The public driver still
rebuilds the earlier work to check the intermediate counts.

## Rival votes

For each maximum, require truth to win on its nine paths and ask
whether a challenger can strictly defeat the original wrong leader
on each of nine disjoint watched paths. Rebuild the lists under
33 free pairs, including the four ties, using the 604js endpoints.

| Watched path | 366 | 288 | 279 | 819 | 845 | 1500 | 280 | 1448 | 748 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Strict challengers per set | 1 | 3 | 4 | 4 | 4 | 5 | 5 | 5 | 6 |

Of 74 conditions, 72 have scalar-verified integer exclusions. Only
challenger index 3 on 748 can beat the leader under either set.
For each such condition the leader retains path 904. All eight
possible defeats there were excluded jointly in each region, 16
checks in total. Thus eight watched paths remain and either 748
or 904 supplies a ninth. A rule allowing abstention needs a separate
analysis. No receiver change, new waveform, general error rate or
delivery gain follows.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
Run from this directory. The public driver regenerates the observation
and prior proofs. The local check reused the paired observation and
replayed the certificates on the new conditions.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_rival604jw test_sets604jv test_maximum604ju test_conflict604jt test_guard604jq test_small604jr
python3 -B rival604jw.py
~~~

Require 20 tests, the census above, 13 new proofs, 74 first
conditions and 16 joint exclusions. Solver choices can affect
proof supports and intermediate counts. Stop on any unverified
condition or count difference.

## Next check 604jx

Sindri · P0 I01 / R03. Classify the 36 possible eight-path sets.
Reuse the known maxima and the earlier eight-vote vectors before
solving any new conditions. Test whether at least eight votes stay
with one wrong word throughout every feasible set. Start with the
first eight watched paths. Check every replacement against the
same truth set, require distinct votes for simultaneous losses and
list any gaps. Smaller tallies remain separate.

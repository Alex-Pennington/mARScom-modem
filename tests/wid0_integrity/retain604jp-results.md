# 604jp · Six correct votes force at least six votes for one wrong word

December 30 · Sindri · P0 I01 / R03 · preliminary mechanism result.

**Reject a unique win at the six-vote maximum.** This covers every
common blend attaining six correct votes on 40126412/8 after the
first 28 strict releases. It leaves open whether a smaller correct
tally could win with the wrong votes dispersed more widely.
No change to production, signal generation or measured deliveries.

[Plan and seven maximum sets](sensitivity604jo-results.md#next-check-604jp)
· [calculation](retain604jp.py) · [tests](test_retain604jp.py)
· [integer check](challenge604jl.py).

## Necessary losses

Keep the 604jo mask with digit 36 free. Require a unique trellis
winner on all 1,536 paths. For every feasible six-path set, require
truth on those paths and intersect with each strict challenge to
the original wrong leader on six paths it previously won. The
counts below refer to conditions on the same weights, not trials.

| Watched path | Possible strict challengers | Tested | Excluded | Feasible |
|---|---:|---:|---:|---:|
| 279 | 4 | 28 | 28 | 0 |
| 280 | 5 | 35 | 29 | 6 |
| 1500 | 5 | 35 | 34 | 1 |
| 366 | 1 | 7 | 7 | 0 |
| 288 | 3 | 21 | 21 | 0 |
| 819 | 4 | 28 | 28 | 0 |

If the original leader retains all six, it already ties truth.
It can lose 280 in six sets and 1500 in one. Only the set
253, 547, 644, 974, 1049, 1315 admits both challenges separately.
Requiring both at once gives a strict integer exclusion. Thus
at most one of the six votes can be displaced at a time.

## The seventh path

Screening additional original votes for short challenger lists
identified path 845. Rebuilding the complete list at its worst
independent extreme gives ten higher scores. Four rivals can
strictly beat it with paired weights. Require each of these
four challenges alongside each of the seven surviving conditions.
All 28 combinations are excluded. The original leader therefore
retains 845 whenever it loses one of the first six votes.

All 147 first exclusions and 29 joint exclusions have integer
certificates. Each uses a nonnegative combination of score
differences that would have to be negative but whose minimum
over all shared weights is positive. The scalar encoder rechecked
both challenge directions. For the seven surviving conditions
the specified paths have unique correct winners and the named
rival beats the leader. These are local feasibility witnesses.
The argument covers even those that might have ties elsewhere.
No sample of full tallies is needed for this upper bound.
A rule allowing a tied path to abstain is outside the proof.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction).
The public driver rebuilds one signal, its all-free bound and the
seven sets. This check used the stored observations and 604jo
witnesses. From this directory run the following.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_retain604jp test_sensitivity604jo test_frontier604jn test_challenge604jl
python3 -B retain604jp.py
# Six votes 7 retained by rival Counter({845: 28, 1500: 1})
~~~

Require the exact table, all joint exclusions and no unclassified
branches. A missing or incomplete list leaves the bound open.

## Next check 604jq

Sindri · P0 I01 / R03. Check the 33 feasible five-path sets in
the same mask. Start with the shortest complete lists on 366, 288,
279, 819 and 845. Use replacement votes only if needed. Establish
at least five votes for the same wrong leader in each region or
name the uncovered conditions and verify any proposed win over
all paths. Keep two through four separate. No additional waveform.

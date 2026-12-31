# 608 · Common-chip estimates left both wrong messages unchanged

December 31 · Sindri · I01 / I03 · cycle 1 · preliminary offline simulation

**Stop substitution.** The [frozen pilot](common608-plan.md) required an
exact gain with a second exact message preserved under exposure. Four
interior words qualified. The two channel estimates agreed with stock on
both exact controls. They disagreed with each other on both corrupt
messages. No alternative reached the marker check and no output changed.

| Paired input | Pairs | Both exact | Both wrong | Neither complete | Eligible | Estimates agree |
|---|---:|---:|---:|---:|---:|---:|
| Half-ms delay with dip | 8 | 6 | 1 | 1 | 2 | 1 |
| Same delay without dip | 8 | 8 | 0 | 0 | 0 | 0 |
| Single path with dip | 8 | 6 | 1 | 1 | 2 | 1 |
| Single path without dip | 8 | 8 | 0 | 0 | 0 | 0 |
| Clean | 4 | 4 | 0 | 0 | 0 | 0 |
| Noise | 4 | 0 | 0 | 4 | 0 | 0 |

Both arms delivered 32/36 exact (88.9%) and 2/36 wrong (5.6%).
No gains or prevented wrongs, no new or changed wrongs, no exact
losses, no changed fragments or endpoints, zero noise EOMs in four.
Instrumented thread CPU over 40 inputs was 12.466 s stock and
12.432 s trial (−0.27%). One paired run cannot establish a speedup.
No sensitivity estimate at fixed recovery rate. No production change,
ARM submission or release recommendation.

The two wrong deliveries share seed 26123504. The middle 40 bits had
25 errors with the echo and 16 on a single path. All other payload
bits were correct. Removing the echo alone did not repair the message.
Both undipped controls were exact. This is one failing seed, not two
independent failures. Only two stock-exact inputs exercised both
estimates (26123502 with an echo and 26123503 without). No population
safety or discrimination claim follows from this split.

An independent byte and endpoint tally matched the scorer. All 40 input
hashes were distinct from one another and from the 120 in 605, 606
and 607 cycle 1. Timing checks on reused 607 cases are excluded.

## Reproduction

Use the research checkout containing [common608.py](common608.py) and
[its tests](test_common608.py), Linux x86_64, Python 3.12.16 and GCC
14.2 with static C++17 support. Run from the repository root.
Keep generated files outside the checkout.

~~~sh
export ROOT="$PWD" PYTHONPATH="$PWD/tests/wid0_integrity"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cd "$D"
python3 -B -c 'import generate,predictive_panel,order523,os,pathlib; generate.build(pathlib.Path(os.environ["ROOT"])); predictive_panel.build(); order523.build()'
python3 -B "$PYTHONPATH/common608.py" order523 common
python3 -B -m unittest test_common608
~~~

Require the exact table and event identities above, no substitutions
and a stop for no exact gain. CPU varies. A completed private run can
be rescored without sending inputs through the receiver again.

~~~sh
python3 -B -c 'from pathlib import Path; import common608; common608.report(Path("common/results"))'
~~~

## Next check · Cycle 2

Sindri owns the remaining I01 / I03 test. Can disagreement identify
a damaged message without flagging a correct one? Freeze a **shadow
flag** for an eligible word with unequal radius-5 and radius-11 decisions.
Leave the stock output untouched even on agreement. Use the same
40-pair design with new seeds 26123600–26123615 only, after confirming
no overlap. Do not retest 26123504. Count whole messages by stock
outcome and flag, with noise, marker, fragment and CPU checks.
Require a flagged wrong, an eligible unflagged exact, zero flagged
exacts, zero changed outputs and no noise completion. Count no
prevented wrongs for a shadow flag. Park on failure or absent exposure.
Reopen substitution only if a distinct channel reference independently
recovers a full correct word on disjoint failures.

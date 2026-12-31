# 609 · The LONG error occurred after the first block

December 31 · Sindri · P0 I05 / I01 · cycle 1 · preliminary simulation.
[Plan](alternate609-plan.md) at [238beab](https://github.com/Alex-Pennington/mARScom-modem/commit/238beab36904ab786e2364d28315549133bbab7d)
and [paired implementation](alternate609.py).

**Stop for no exposure.** Stock and trial both delivered 19/20
stress messages and 2/2 strong controls exactly (21/22 signals,
95.5%). One shared wrong, zero missing signals, zero noise EOMs in
two controls. No exact gain, exact loss, prevented wrong, new wrong
or changed payload. No first block qualified on any pair. These data
cannot establish whether a first-block retry works.

At −5 dB all five seeds were exact at each of (−75, −100), (−75, +100)
and (+75, −100) in Hz and ppm. At (+75, +100), 26123703 had 11
incorrect bits at zero-based positions 585–599, entirely within bytes
73 and 74. The first 576 bits were exact, as were all bits after
the error event. The first EOM was correctly located at bit 960.
One failure across five correlated four-corner groups cannot isolate
the cause as either clock or carrier sign. Sign agreement did not
enter the selection rule.

An independent endpoint and byte check matched the transition counts.
All 24 inputs had distinct hashes, also disjoint from the previous 200.
Instrumented thread CPU 54.406 s stock and 53.415 s trial. The full
retry cost is unknown because none qualified. No speedup or fixed-rate
dB estimate, no production change and no ARM submission. Reopen first
block work only with a disjoint exposed failure.

## Reproduction

From the research checkout containing [the tests](test_alternate609.py)
on Linux x86_64, Python 3.12.16, GCC 14.2 with static C++17 support,
use an empty private directory.

~~~sh
export ROOT="$PWD" PYTHONPATH="$PWD/tests/wid0_integrity"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cd "$D"
python3 -B -c 'import generate,predictive_panel,order523,os,pathlib; generate.build(pathlib.Path(os.environ["ROOT"])); predictive_panel.build(); order523.build()'
python3 -B "$PYTHONPATH/alternate609.py" order523 alternate
python3 -B -m unittest test_alternate609
~~~

Expect the exact counts above and a stop with no exact gain. CPU varies.

## Terminal block check

Sindri · I05 / I01 · cycle 2. Check the failure and three controls
on 26123703. Verify hashes and complete stock decisions against cycle 1.
Record first, refined, exact closed path under the original refinement
scores, and exact closed path after retraining on the refined word.
Compare payloads only after decoding. This separates approximate
tail-biting traceback from contaminated training.

For a nonweak second LONG block containing a byte-aligned EOM, try the
retrained closed path using all 64 initial states. Require both
directional comparisons from cycle 1, identical marker and trailing
bits, and unchanged first block. No first/refined disagreement required.
The arm sees no truth, expected length or error location. Reject on a
changed wrong, any exact loss or endpoint change. If and only if this
recovers the entire selected message while preserving the others,
test two fresh stress seed groups 26123800–26123801 across the same
four corners and two high and two noise controls 26123805–26123808
under the same whole-message gates. Count no selected gain as validation.
Park this failure if the check fails. No tuning.

## Terminal decision

**Park 26123703 after cycle 2.** All four regenerated waveform hashes,
truths, non-timing stock counters and delivered bytes matched cycle 1.
The [instrumented comparison](terminal609.py) exposed all four.
Counts below are incorrect payload bits within the terminal 384 bits.
The first 576 bits remained exact throughout the delivered messages.

| Hz, ppm | Initial | Refined | Closed, same scores | Closed, retrained |
|---|---:|---:|---:|---:|
| −75, −100 | 42 | 0 | 0 | 0 |
| −75, +100 | 66 | 0 | 0 | 0 |
| +75, −100 | 55 | 0 | 0 | 0 |
| +75, +100 | 147 | 11 | 11 | 11 |

The exhaustive start-state search reproduced all four complete refined
blocks. The approximate traceback therefore does not explain the
remaining errors on these scores. On the fourth input earlier and later
predictions both favored the new word, but its only changes corrected
padding at second-block indices 494, 496, 498 and 501. The guard kept
stock. No first marker moved and no wrong payload improved. Both arms
retained 3/4 exacts and the shared wrong with zero transitions. These
are selected replays, excluded from fresh totals. Instrumented CPU
8.846 vs 9.092 s includes both diagnostic searches. No dB claim.
No conditional holdout opened. Reopen only with a new independently
effective decoder for within-block error events. No modem change.

After the original run above, expect the exact table, one supported
proposal, no edits and a stop before fresh trials.

~~~sh
python3 -B "$PYTHONPATH/terminal609.py" order523 alternate/results terminal
python3 -B -m unittest test_terminal609
~~~

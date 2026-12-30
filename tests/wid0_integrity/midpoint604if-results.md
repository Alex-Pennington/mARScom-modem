# 604if · Half phase misses the remaining raw-only word

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**Reject midpoint coverage.** On 40126412/8 none of the 1,536
midpoint rescorings reached truth. The nearest was six bits away.
The sole raw hit was at start state 41, rank 24 of 24. On that
same training path, the midpoint produced 28 errors and full
compensation 25. The exact raw rescore is at the search boundary.

[Plan](distance604ie-results.md#next-check-604if) ·
[observer](midpoint604if.py). Accumulate the same frequency
increments as the receiver without wrapping. Rotate a copy of the
raw correlation by minus half that sum before each symbol update.
Keep both original views, the search and the return unchanged.
For each exact midpoint hit count exact compensated and raw
outputs on that path. The overlap columns are not exclusive.

| Seed / word | Midpoint exact | States | Also full | Also raw | Neither | Minimum errors |
|---|---:|---:|---:|---:|---:|---:|
| 40126412 / 8 | 0 | 0 | 0 | 0 | 0 | 6 |
| 40126433 / 2 | 1,075 | 64 | 1,014 | 1,032 | 5 | 0 |
| 40126433 / 5 | 73 | 32 | 56 | 45 | 6 | 0 |
| 4808118 / 3 | 1,531 | 64 | 407 | 1,531 | 0 | 0 |
| 4909261 / 4 | 630 | 63 | 360 | 552 | 47 | 0 |

The two necessary-recovery controls retained access. All four
synthetic inputs matched [604ib](access604ib-results.md) on
waveform digest, normalized outputs and every original trace line.
No new decisions. Paths are dependent and these selected cases
do not estimate performance. Use [604hy setup](stages604hy-results.md#reproduction).

~~~sh
python3 -B -m unittest test_midpoint604if
python3 -B midpoint604if.py
~~~

## Next check 604ig

Sindri · P0 I01 / R03. Check whether rank 24 marks truncated
training support. Observe ranks 25 through 48 per state on
the same five words only. Preserve the 24-path native recovery
and verify all original labels and stock returns. Require truth
on a common raw and compensated path in two states at 12/8 and
retained control coverage. Check midpoint separately. Reject
this width if either fails. Unlike [604an](rank604an-results.md),
test rescore outputs from added training labels, not the rank of
the reference as an input label. No wider sweep or substitutions.

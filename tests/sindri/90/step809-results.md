# 809 · Two routes to the same 150S block decisions

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/233e5d7cd034adde4a449554ed31d3821a2647bf/SINDRI_STATUS.md)

**Keep both explanations open.** Doubling the input still cleared all
42 errors after quartering the feedforward LMS step. Quadrupling the
step alone also cleared all 42, with smaller minimum margins on all
four noisy cases. Merely quartering the step at stock level produced
79 errors, 64 on bits previously correct, including six on previously
exact 8030102. Reject that control as a remedy. All comparisons are
offline counterfactuals on previously seen signals. No delivery change.

| Noisy payload | Stock | Double level | Double, quarter step | Quarter step | Fourfold step |
|---|---:|---:|---:|---:|---:|
| 8030101 | 14 / −46 | 0 / 544 | 0 / 507 | 24 / −764 | 0 / 73 |
| 8030102 | 0 / 111 | 0 / 446 | 0 / 473 | 6 / −129 | 0 / 323 |
| 8030103 | 22 / −118 | 0 / 458 | 0 / 471 | 38 / −1158 | 0 / 124 |
| 8030104 | 6 / −204 | 0 / 414 | 0 / 424 | 11 / −209 | 0 / 374 |

Cells give wrong bits in release record 7 and the minimum cost of one
closed rival relative to truth in coded block 7. All four level-matched
clean twins scored 0 / 1270 in every arm. No earlier or later errors
in the 776-bit snapshot, and no change in marker detection there.
Final EOM and delivery are outside this diagnostic.

For fixed decisions, an LMS feedforward update contains one input
factor, and applying that update to the next sample contributes another.
Doubling the input and quartering the step cancels that nominal factor
of four. The existing taps, instantaneous error and feedback decisions
can still change the trajectory. [Temporary observer](step809.py)
alters only frames 252–287, with tracking LMS feedforward step 0.020,
0.005 or 0.080, feedback fixed at 0.008. A five-symbol lookahead crosses
the boundary before the step changes. As in [806](gain806-results.md),
the rolling replay substitutes only the 180 soft values of coded block 7.
The test knows the impairment location and freezes adjacent decisions.
It cannot identify the cause of the [whole-stream result](stream807-results.md).

## Reproduction

Follow [806](gain806-results.md) with its retained log outside Git.
From the research checkout run

```sh
python3 -B "$p/step809.py" . "$job" > "$d/809"
python3 -B "$p/check809.py" "$d/809" "$d/806"
```

[Checker](check809.py) requires the same eight inputs and baseline
observations, exact 806 stock and doubled soft vectors, stock rolling
parity and agreement between two rival searches. Expect 40 rows with
seed, arm, intervention, margin, earlier, record, later and newly wrong
bit counts and marker change. Match the table exactly.

Next isolate the role of pre-existing taps on disjoint payloads.
In a copy at the start of frame 252, scale the entire feedforward delay
line by two, halve its taps, double future inputs and quarter the step.
Require equalized symbols and soft values identical to unity throughout
the block before restoring just the original tap scale in a separate
arm. Keep control inputs and feedback unchanged. A failure of parity
invalidates the interpretation. Keep [PR #100](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/100)
unchanged while independent validation is pending.

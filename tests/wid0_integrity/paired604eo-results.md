# 604eo · Comparing one rival at a time restores every wrong confirmation

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject equal weights.** In all ten comparisons, different words
gave the two worst individual tap margins. Combining scores for
the same rival restores all four lost exact confirmations but also
confirms all three wrong words. No rival beats its teacher on both
taps. This is a diagnostic of self-training on fixed lists.

[Plan](confirm604en-results.md#next-check-604eo) ·
[observer](paired604eo.py) · [tests](test_paired604eo.py)

For each proposal keep its own training labels. Compare against
each other word in its saved pool. The margin is the smallest
teacher minus rival sum. The last column gives the range of earlier
tap weight a that confirms the proposal with center weight 1−a.
Require every weighted margin above 1e−9. Intersect each strict
interval with [0, 1]. Bounds shown to six decimals.

| Signal / block / rank | Errors | Sum margin | Confirming range |
|---|---:|---:|---|
| 4803416 / 2 / 1 | 0 | 364.603147 | (0.148244, 0.692149) |
| 4803416 / 2 / 2 | 20 | 308.163487 | (0.364459, 1] |
| 4803416 / 6 / 1 | 21 | 91.440424 | (0.360180, 0.716293) |
| 4803416 / 6 / 2 | 21 | 14.125654 | (0.449125, 0.889606) |
| 4903364 / 1 / 1 | 0 | 2473.609867 | [0, 1] |
| 4905631 / 1 / 1 | 0 | 4110.179455 | [0, 1] |
| 4905631 / 5 / 1 | 0 | 1891.471654 | [0, 0.968335) |
| 4801523 / 1 / 1 | 0 | 85.393108 | [0, 0.589595) |
| 4801523 / 2 / 1 | 0 | 158.323338 | (0.190640, 1] |
| 4801523 / 4 / 1 | 0 | 2992.374652 | [0, 1] |

An earlier weight above 0.190640311015 and at most about
0.360179742558 separates these ten proposals. Freeze a = 1/3
inside the interval for a challenge. This is a fit using known
labels. None of the ten now supplies independent validation.
Block 6 lacks truth and this rule cannot supply it. No change to
decoding, delivery, or integrity protections.

## Reproduce

Use B from [604en](confirm604en-results.md#reproduce). Compare
counts exactly, margins and interval boundaries within 1e−6.
Five targeted tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/paired604eo.py" "$B"
(cd "$P" && python3 -B -m unittest test_paired604eo test_confirm604en)
~~~

## Next check 604ep

Sindri, P0 I01 / I04 / R03. Without changing any list, test
the frozen one-third earlier weight on all first eight proposals
of each of the eight pools, in saved split-score order. Keep the
ten fitted proposals separate from the 54 additional wrong rivals.
Require seven strict exact confirmations and zero wrong ones.
If a wrong word confirms, bound the common ratio again over all
64 and identify the conflicting inequalities. Shared signals make
this a falsification check only. Keep 32126442 untouched.

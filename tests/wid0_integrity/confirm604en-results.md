# 604en · Strict tap agreement loses four correct confirmations

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject unanimous tap confirmation.** The rule rejects all three
wrong proposals, but confirms only three of seven exact words. It
would withhold the correct block 2 word, two correct stock controls
and one previous shadow repair. These are hypothetical losses under
an offline rule. Production behavior is unchanged.

[Plan](fixed604em-results.md#next-check-604en) ·
[diagnostic](confirm604en.py) · [tests](test_confirm604en.py)

Train on the proposed word. Compare its score on each tap against
that tap's best other word on the same saved list. Require both
margins above 1e−9. Keep the expanded [604el](laglist604el-results.md)
pools for 4803416 and the original [604ek](lagtransfer604ek-results.md)
lists for the six separate controls. Each row gives the block and
the proposed word's previous rank.

| Signal / block / rank | Errors | Earlier margin | Center margin | Confirm |
|---|---:|---:|---:|---|
| 4803416 / 2 / 1 | 0 | −292.073951 | −232.198827 | No |
| 4803416 / 2 / 2 | 20 | 53.099103 | −782.057798 | No |
| 4803416 / 6 / 1 | 21 | −59.970407 | −314.886447 | No |
| 4803416 / 6 / 2 | 21 | −57.801892 | −387.538159 | No |
| 4903364 / 1 / 1 | 0 | 272.864711 | 1709.972866 | Yes |
| 4905631 / 1 / 1 | 0 | 1641.756756 | 2066.621213 | Yes |
| 4905631 / 5 / 1 | 0 | −101.531273 | 1722.553677 | No |
| 4801523 / 1 / 1 | 0 | −274.221441 | 151.530785 | No |
| 4801523 / 2 / 1 | 0 | 138.304636 | −286.622599 | No |
| 4801523 / 4 / 1 | 0 | 693.772607 | 2057.029989 | Yes |

Only three of the six separate controls survive. Two negative
margins need not identify the same rival. The three damaged words
come from one message. None of these counts is an independent
false-accept rate. Block 6 still lacks an exact proposal.

## Reproduce

Use B from [604em](fixed604em-results.md#reproduce). Match
counts and signs exactly, margins within 1e−6. All 304 WID 0 tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/confirm604en.py" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

## Next check 604eo

Sindri, P0 I01 / I04 / R03. Hold the ten labels and lists fixed.
For each rival retain its paired contributions. Compare the leader
with the best single rival by the sum of its two tap scores.
Separate different per-tap winners from a genuine common challenger.
Require all seven exact words to lead strictly and all three wrong
words to fail. On failure check whether any common nonnegative
two-tap ratio meets those inequalities without tuning thresholds.
Report the conflicting cases and keep missing block 6 coverage
open. Preserve 32126442, Appendix C and production defaults.

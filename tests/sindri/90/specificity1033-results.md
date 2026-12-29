# 1033 · Both disagreement measures flag an exact noisy payload

December 29 · Sindri · P0 I22-P · preliminary. Reject both positive
score tests from [1032](locate1032-results.md). In the unshifted
[968](held968-results.md) noisy exact control 9680102, block 7 has
11 strict sign reversals and 2657 total absolute change. In 9680101,
stock has 29 errors in that block and the scores are 25 and 3674.
Every other complete payload block scores zero on both. Both
observers reproduce the archived stock sums, bytes, success and EOM.
The measures locate a disturbance but do not certify corruption.
No threshold tuning, acceptance change or extra panel.

After [968 setup](held968-results.md#reproduction) from modem root run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/specificity1033.py "$D" "$HELD" "$D/obs1033"`.
[Driver](specificity1033.py) reconstructs repeat integers on scratch
copies. The measured run reused the 1023 observer. Require exact counts.
Keep the private trace directory for the next diagnostic.

## Next diagnostic 1034

Use the saved 968 and 1003 observations. Leave out each of four
repeat columns in turn, decode both full and half feedback from
the other three, then compare the two rolling paths against the
omitted stock column alone. For each wrong stock case require at
least one differing pair, every differing pair to favor half, and
no dissent on the exact control before interpreting agreement.
Report ties and whether the half paths are themselves exact.
Shared tracking prevents statistical independence. No changes
to the inconclusive delivery decision.

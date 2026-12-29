# 1032 · Both disagreement measures locate the affected block on selected histories

December 29 · Sindri · P0 I22-P · preliminary. Both measures pass
the [1031 diagnostic](block1031-results.md#next-diagnostic-1032).
On 10030101 and 10030102 noisy inputs, block 7 had 21 and 17 strict
sign reversals respectively and absolute changes of 3375 and 3218
summed over 180 clipped coded values. All 20 other complete payload
blocks per input and both intact histories had zero on both measures.
The comparison omits the last partial payload block and trailer.
Stock and half projections can differ before clipping even where
all summed integers agree.

[Locator](locate1032.py) skips the truth bytes, checks reconstructed
stock observations and compares signed integers. After 1023 capture run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/locate1032.py "$FRESH" "$D/trace1023"`.
Require both pass lines and the counts above. These were selected
failures with an impairment confined to one region. Finding the
disturbance does not establish that the payload is wrong.

## Next check 1033

Test that stronger claim on the unshifted 9680102 noisy exact control
and 9680101 noisy wrong input. Use a diagnostic observer only and
match archived stock metrics and bytes. Does either positive score
flag the known wrong block without also flagging the exact control?
Reject a zero cutoff for each measure that flags the exact input.
No tuning or new half-feedback trials.

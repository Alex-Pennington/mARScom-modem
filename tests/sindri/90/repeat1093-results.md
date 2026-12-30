# 1093 · A five-error rival explains the two-unit margin

December 30 · Sindri · P0 I22 Playback · Preliminary [cost attribution](cost1092-results.md#next-check-1093).
**The terminal winner beats truth by 16 cost units, not two.**
On 9680101 omitting repeat 1, forcing any one of bits 662–664
correct produces the same five errors at 647, 648, 649, 653 and
656. That path already beats truth by 14. The three-error winner
beats it by two, reconciling all three [1092](cost1092-results.md)
margins. Correcting a single bit by constraint does not restore
the payload. This rival differs from both [rolling paths](rival1035-results.md).

The [driver](repeat1093.py) compares a fixed flip of 662–664 to
truth on the half-feedback observations. Positive favors truth.
Repeat columns are unclipped. Paired entries give raw then clipped
sums. The same flips change ten coded positions on both inputs.

| Seed | Repeat 0 | 1 | 2 | 3 | Omit 1 | Omit 0 | Full |
|---|---:|---:|---:|---:|---:|---:|---:|
| 9680101 | 168 | 660 | −126 | −58 | −16 / −16 | 476 / 462 | 644 / 568 |
| 9680102 | 458 | 264 | 572 | 360 | 1390 / 1390 | 1196 / 1196 | 1654 / 1620 |

Clipping affects none of the differing positions on the failure.
Restoring repeat 1 changes the sign and the terminal word becomes
exact. Omitting 0 still gives a different nine-error winner despite
a positive contrast. The other seed is exact throughout. These are
dependent comparisons on existing metrics. No change to acceptance.

After [1033 setup](specificity1033-results.md) require all table
values, cost reconstruction and exact mismatch sets.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/repeat1093.py "$D/obs1033"
~~~

## Next check 1094

Score the five-error rival alone and jointly with the trio on the
same columns. If the errors are independent in the convolutional
code the joint gap should be −30 after omitting 1. Identify the
shared coded positions and their exact contribution to any
departure. Verify the true joint gap cannot beat the reconstructed
winner. Compare both full controls and omit 0. No new waveform.

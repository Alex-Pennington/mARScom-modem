# 878 · The waveform distinguishes the known three-bit alternatives on 7700121

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6e2bc440cb42d71d0dee5c0fd7cb52384ab1c50a/SINDRI_STATUS.md)

**Preliminary diagnostic with known positions.** Truth gave strictly
lower squared error than all seven rivals on each of four related
conditions. The [rank conflict](rank877-results.md) therefore does
not demonstrate an absence of waveform evidence. It still leaves
the receiver without a safe way to select the positions or decide
whether to change anything. No new candidate or corrected output.

| Condition | Nearest rival differs at | Rival minus truth | Stock minus truth |
|---|---:|---:|---:|
| Aligned | 1276 | 35,495,018 | 78,969,146 |
| Advance | 1276 | 34,786,246 | 41,616,610 |
| Delay | 1276 | 36,458,472 | 0 |
| Echo | 919 | 44,557,633 | 44,834,333 |

Squared PCM units, nearest integer. Render all combinations of
919, 1187 and 1276. Fit one 49-tap response per condition on
40,126 windows where all eight waveforms are identical. Score only
the 1,371 remaining windows. All fits have rank 49. The delayed
exact control favors no change. The scalar channel using the
pinned filter coefficients and the independent array implementation
gave identical PCM. No ARM audio identity or population claim.

## Reproduction

Use [877 setup](rank877-results.md#reproduction), NumPy 2.3.5
and Python 3.12. Run the [diagnostic](joint878.py).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/joint878.py "$B/appc_tx"
```

Require the exact windows, ranks and nearest rivals, with costs
within one squared PCM unit of the table. Keep both [772](paired772-results.md)
and [774](noise774-results.md) vetoes. Next hold the same received
samples and the challenged correct bit fixed. Compare it with
all other bits taken from stock versus truth to isolate the role
of errors elsewhere in the reconstruction.

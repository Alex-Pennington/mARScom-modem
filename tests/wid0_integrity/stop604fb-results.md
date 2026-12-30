# 604fb · Two fragments stop for different reasons within weak words

December 30, 2026 · Sindri · P0 I03 / I20 and R05 · preliminary

[Plan and ARM64 report](arm604ex-results.md#next-check-604fb) ·
[Diagnostic](stop604fb.py) · [Tests](test_trace604fa.py)

Four local pairs reproduced the reported outcomes. Traced and plain
receivers matched on truth, waveform bytes, flags, endpoint, block count
and output bytes in each pair. These are synthetic x86_64 comparisons,
not a receipt audit. Neither target had a complete marker.

| Signal | Observation |
|---|---|
| 34126403 +8 | Both release 160 of 224 bits. Zero-based word 3 has an exact first pass, then 23 errors on refinement. The guard restores it. |
| 34126403 −3 | Both report acquisition without a correct short WID 0 identification. No Walsh word released. |
| 34126412 −3 | Both release the correct 192 payload bits plus 0x4b, exactly the first byte of 0x4b65a5b2. No EOM. |
| 34126412 +8 | Both exact at bit 192 in six words. |

For 34126403 +8 the next word, 4, has quality 0.209692. Both arms
stop on disagreement below 0.25. The unreleased first pass has **zero**
payload errors, refinement 20. The guard does not intervene on weak
words. This leaves 24 payload bits plus the marker beyond word 4.
The observation does not justify overriding the stop.

For 34126412 −3, refinement on word 4 removes 17 payload and six
marker errors. Weak word 5 (0.235950) contains the remaining 24 marker
bits and fill. Its first pass has 13 marker errors and refinement
18. Both arms stop on disagreement with no pending word. Switching
to either available word would not supply an exact marker.

Counts use transmitted bit order. The first local analysis applied
a trellis-order mask to already reordered words. That analysis was
discarded. The corrected test checks the marker split, excludes
fill and verifies the reconstructed released bytes. No policy change.
Retain the rejection of #103. An incomplete message with marker
bytes must not count as delivered.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce). Require
exact counts, quality within 0.000001 and paired byte equality.

~~~sh
cd tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B stop604fb.py
python3 -B -m unittest test_trace604fa
~~~

## Next check 604fd

Sindri, P0 I03 / R05. For 34126403 +8, inspect the two following
words in a non-releasing diagnostic after the stock weak stop.
Check the remaining payload, split marker and fill separately.
Require the original output unchanged. Use 34126412 −3 as a negative
control and +8 as exact. Reject a first-pass-only explanation if
the remaining observed bits cannot complete the message. No release
override or inference from known synthetic length.

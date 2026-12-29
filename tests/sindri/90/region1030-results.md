# 1030 · The 18 rival positions repair only one of two Playback histories

December 29 · Sindri · P0 I22-P · preliminary. [Plan](sites1029-results.md#next-diagnostic-1030).
Exchange stock and half-feedback sums inside each named set or
everywhere outside it. Counts are rolling / terminal payload errors
on the original saved histories.

| Noisy seed | Only 18 rival sites | Except 18 sites | Only 84 positions | Except 84 positions |
|---|---:|---:|---:|---:|
| 10030101 | 23 / 23 | 0 / 0 | 14 / 13 | 0 / 0 |
| 10030102 | 0 / 0 | 8 / 8 | 0 / 0 | 8 / 8 |

Both intact controls stayed exact. The 18 positions are the coded
differences of the [1016 rival](later1016-results.md). The wider
region covers coded indices 1356–1439. For 10030102 either complete
set suffices. Restoring either complete set to stock loses exact
recovery. This does not establish individual necessity. For 10030101
neither set suffices. Reject a shared repair confined to that region.
These sets were selected using truth. No delivery test or new candidate.

After [1023](feedback1023-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/region1030.py "$FRESH" "$D/trace1023"`.
[Driver](region1030.py) uses the [1029 scorer](sites1029.py) with
explicit regions. Require the table and both 1024 anchors. The original
two-site mode was also checked after adding this option.

## Next diagnostic 1031

Use the same reciprocal comparisons on coded positions 1260–1355,
the earlier portion of block 7, then the whole block 1260–1439.
Require zero rolling and terminal errors on both noisy and both
intact records to establish local sufficiency. No additional seeds
or receiver runs. Keep the 1025 and 1028 decisions unchanged.

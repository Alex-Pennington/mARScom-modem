# 877 · The remaining 12800US errors compete inside one block

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6a1b8c5acb5ca3ebeb61a049ae95e4b1b24cc22b/SINDRI_STATUS.md)

**Local x86_64 diagnosis.** On 7700121 the file and stream paths
matched in output, soft values, clean flag and variant. All four
240-byte inputs ended cleanly at 1920 bits. The exact 120-byte
control passed. The [controller report](pi876.md) and local error
positions and choices agree. There are no paired ARM input hashes
here. Both problematic bits precede the first 1536-bit boundary.

| Condition | Wrong positions before | Three smallest magnitudes by bit index | Frozen change | Remaining |
|---|---|---|---|---|
| Aligned | 1187, 1276 | 1187, 919, 1276 | 1187 | 1276 |
| Advance | 1187 | 1276, 1187, 919 | none | 1187 |
| Delay | none | 1276, 1187, 1028 | none | none |
| Echo | 1276 | 1187, 1276, 1199 | none | 1276 |

Bit numbers start at zero. Both errors are in the same block,
unlike the [771 tail misses](blocks771-results.md). A single choice
per block misses the second aligned error and the two rank-two
errors. Rank two is correct on the delayed control. Keep the
[deep dip veto](paired772-results.md). Neither ranks nor agreement
alone justify changing a delivery.

## Reproduction

Use the [771 local build](blocks771-results.md#reproduction) of
the [pinned workload](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/c7fe3eeee49bb670361ad2b5b415bceb321a3d33/workloads/marscom-modem/sindri-i23-global-arm64).
With B pointing to the extracted local bundle, run from the modem root.

```sh
python3 -B tests/sindri/90/rank877.py "$B"
```

The [driver](rank877.py) checks the task source hash, prints ranks
after selection in a temporary copy and runs the original verifier.
Require exit zero and the table. Next compare the two known positions
and correct bit 919 using identical training windows and a joint
waveform contrast. This is retrospective, not a selection rule.

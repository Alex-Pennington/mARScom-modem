# 792 · Block 10 reliability magnitudes explain the noisy step divergence

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9c9ed231643770e7727b48c4192015eb5a1b2bd2/SINDRI_BACKLOG.md)

**Preliminary mechanism. Reject as a repair.** In [790](noise790-results.md)
step 7900202 the file and stream differ at 314 of 360 combined
inputs in block 10. All 314 differ only in magnitude. Another 2714
values differ outside the block. Substituting just the 314 file
magnitudes changes the stream margin at bit 1850 from −18 to +14
at the block boundary. Substituting only the 2714 others leaves
it at −18. Native traceback still favors the wrong bit either way.

| Input source on that step | Bit 1850 margin at native decision / 1980 / 2160 | Wrong payload bits at the same three traceback settings |
|---|---|---|
| Stream | −51 / −18 / −18 | 12 / 4 / 4 |
| File block 10, stream elsewhere | −20 / +14 / +14 | 8 / 0 / 0 |
| Stream block 10, file elsewhere | −51 / −18 / −18 | 12 / 4 / 4 |
| File | −20 / +14 / +14 | 8 / 0 / 0 |

For all eight observations, swapping block 10 alone reproduced
the file payload and 32 marker decisions bit for bit. Swapping
everything else reproduced the stream. This held at the native
35-step setting and both full-survivor horizons. No sign reversal
occurred in the block. Three turns had a single zero-status change
each. Leaving those unchanged and swapping only nonzero magnitudes
of like sign produced the same comparisons.

At native traceback this substitution left one accepted ramp error
and eight accepted step errors. On the rejected 7900201 step it
restored the marker with 41 wrong bits including three newly wrong.
Even at 2160 inputs that step retained 18 errors with one new.
The rejected ramp retained 40 with seven new. No edits before bit
1800. All four full/dip controls exact throughout. File values use
future samples. These are paired offline diagnostics, with no new
live decision, independent replication or #95 gain.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/swap792.py . ../cluster783
```

[Driver](swap792.py) regenerates the two sigma 9000 payloads and
all four arms. This analysis reused the 790 observations. Require
the in-code identity checks, table and counts. Read stream success,
like-sign magnitude count, reversal and zero-change indices and
outside count. Four groups in table order each report payload errors,
new errors versus native stream, prior edits and marker under
[791](margin791-results.md) traceback settings. An extra magnitude-only
group appears for zero or sign changes. Last are the four margin
triples. Next split changes to clipped and unsaturated metrics on
these observations before testing any causal rescaling.

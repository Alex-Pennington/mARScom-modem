# 946 · Block seven transfers both error sets but its halves act differently

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/715ad3a5c919a6f4eec070fb04bb619d1175cf4a/SINDRI_STATUS.md)

**Localize both losses to the combined input of block 7.** On the
two noisy [942](factor942-results.md) pairs, moving this block from
the 5.25-sample recording into the exact decode transfers the entire
wrong set. Restoring just this block reverses both losses despite
102 and 334 other changed values respectively. Reject a shared
half-block explanation.

| Seed | Exchanged indices inclusive | Changed | Delayed into base errors | Base into delayed errors |
|---|---|---:|---|---|
| 9400101 | 1260–1439 | 157 | Original 12 | Exact |
| 9400101 | 1260–1349 | 75 | Different 5 | Exact |
| 9400101 | 1350–1439 | 82 | Exact | Different 5 |
| 9400102 | 1260–1439 | 136 | Original 6 | Exact |
| 9400102 | 1260–1349 | 70 | Exact | Original 6 |
| 9400102 | 1350–1439 | 66 | Original 6 | Exact |

Original sets are the [943 positions](split943-results.md).
The five errors at 649, 652, 653, 656 and 657 share only 657 with
the twelve. All positions are zero-based LSB first. Unmodified
native Viterbi replay reproduces both input pairs. The exchanges
measure payload decisions only, with no admission or EOM replay.
No evidence that the combined values alone identify bad inputs.
Next isolate sign changes from reliability changes.

## Reproduction

Use [942 setup](factor942-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/swap946.py "$D" "$FACTORS"
```

Require [driver](swap946.py) exit zero and exact table and sets.

# 826 · Both centered controls defeat the trailing probe screen

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/400511d48d99a3d414721188ffe677bc2866bf71/SINDRI_STATUS.md)

**Reject transfer.** Trailing probe error cleared both ranking checks
in 4/6 noisy cases. Prior probes cleared 5/6. The required result was
6/6. Neither signal cleared both centered controls. Do not use either
as a general repeat reliability score.

| Seed suffix | Timing | Wrong / correct / zero repeats | Prior pooled / within | Trailing pooled / within | File / stream wrong bits |
|---|---|---|---|---|---|
| 101 | Early | 187 / 516 / 17 | .59960 / .58621 | .57132 / .52217 | 0 / 0 |
| 101 | Center | 162 / 545 / 13 | .53449 / .50798 | .56196 / .49468 | 0 / 0 |
| 101 | Late | 217 / 497 / 6 | .62110 / .58677 | .64160 / .59111 | 0 / 0 |
| 102 | Early | 206 / 506 / 8 | .62257 / .56576 | .61409 / .54989 | 0 / 0 |
| 102 | Center | 211 / 492 / 17 | .47998 / .46604 | .48892 / .50585 | 5 / 5 |
| 102 | Late | 191 / 512 / 17 | .62034 / .59848 | .63122 / .59091 | 0 / 0 |

Both stock paths accepted 12/12 sequence EOMs, 5/6 noisy and 6/6 pure
payloads exact per path. Both counted five bad bits in four bytes
on centered 8260102. Counts alone do not establish identical errors.
Streaming block 7 passed before finish with wrong bits 655, 656, 693,
695 and 696. Full-history and rolling decisions agreed at release.
This extends the known I22 failure on the pinned baseline. No change
to production, no comparison against a new decoder. Two independent
seeds, three timings per seed. No rate or live latency inference.

## Reproduction

Use [683 setup](reliability683-results.md#reproduction) and the
[bounded generator](hold826.py) for seeds 8260101–102. It uses
[812](shift812-results.md) early and late plus [813](center813-results.md)
centered windows, each with a matched pure control.

```sh
python3 -B "$p/hold826.py" . "$job" > "$d/826"
python3 -B "$p/check826.py" "$d/826"
```

[Check](check826.py) verifies all 12 PCM identities are distinct,
truth is constant within each seed, native release and every state
metric replay, and all four-repeat sums match after clipping. Require
exact counts and AUC within 0.00001. Next split the two error groups,
compare costs under both shifts and bound what decreasing weights on
trailing probe error could accomplish even with truth.

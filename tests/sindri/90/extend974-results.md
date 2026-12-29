# 974 · Early decisions reverse before the thirteenth restored step

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3ddc4f0ec41d1856be489c68d3d1f0fe1e527961/SINDRI_STATUS.md)

**Preliminary.** Extending the [973](context973-results.md)
reverse exchange does not monotonically approach the zero-delay
rolling payload. The first complete match occurs at extension 13.
That match still has 29 bit errors. The best full word stays
unchanged with 32 errors. On 9680102 both words stay exact at all
14 extensions. These are two cached inputs with correlated edits.

| Steps restored starting at 706 | Differences from zero-delay rolling output, decoder order | Errors against truth |
|---|---|---:|
| 0 | 673,677,678,680,682,684 | 31 |
| 1 | 673,680,682,684 | 33 |
| 2–4 | 680,682,684 | 32 |
| 5–6 | 681,684 | 31 |
| 7 | 684 | 30 |
| 8–9 | 682,684 | 31 |
| 10–12 | 684 | 30 |
| 13 | none | 29 |

Bit 681 was absent from the original six differences. At 8,
bit 682 differs again. Even the first step reduces the number
of disagreements while increasing the number of errors. Reject
agreement count as evidence of payload integrity.

## Reproduction

Reuse the [968 setup](held968-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/extend974.py "$D" "$HELD"
```

[Driver](extend974.py) asserts native rolling parity, identical
best full words and no influence after each bit's decision time.
Require the exact table and 14 exact controls. Next separate tied
from strictly cheaper paths at the changing decisions.

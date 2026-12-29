# 975 · Strict cost reversals explain both unstable bits

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3320fd89cc9e10d850b6613116962f54db132a5d/SINDRI_STATUS.md)

**Preliminary.** No tie decides either bit. Constrain one bit in
the trellis, allow all initial-state-zero histories and all end
states, and minimize the cost at its 34-step decision horizon.
A negative gap means the cheapest path with that bit wrong costs
less than the cheapest with that bit correct. Truth labels the
two costs only after both have been computed.

| Right extension | Gap at 681 | Gap at 682 |
|---|---:|---:|
| 0–1 | 62 | −56 |
| 2 | 38 | −56 |
| 3–4 | 28 | −56 |
| 5–6 | −22 | 32 |
| 7 | 24 | 32 |
| 8 | 36 | −8 |
| 9 | 64 | −8 |
| 10–13 | 12 | 32 |

At 5 one correct and one wrong bit exchange roles. At 8 a correct
bit becomes wrong despite an improving margin on its neighbor.
On control 9680102 all decisions remain correct, minimum gaps 774
and 642. This rules out tie-breaking on these bits. A margin
threshold from two selected positions cannot establish integrity.

## Reproduction

Use [974 inputs](extend974-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/conditional975.py "$D" "$HELD"
```

[Driver](conditional975.py) checks each chosen cost against the
conditional minima and rolling outputs against native replay.
Require 56 matching bit decisions, the table and control minima.
Next test whether the two consecutive outputs jointly minimize cost
at either decision step, separately from their correctness.

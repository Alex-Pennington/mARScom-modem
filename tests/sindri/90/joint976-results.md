# 976 · Agreement at both decision times can favor the same wrong pair

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7d558db02d0f3b12f15f64ca1e3ea854ec27d795/SINDRI_STATUS.md)

**Reject two-time agreement as a correctness test.** For bits
681–682 the emitted pair minimizes at least one of the two joint
costs on every 974 input. Each horizon has a unique winning pair.
Requiring both horizons would retain seven wrong pairs and reject
all five correct target pairs. Both controls and variants are
dependent within a seed. These are bit pairs, not whole deliveries.

| Extension | Emitted pair correct | Emitted excess at 715 / 716 | Correct excess at 715 / 716 |
|---|---|---|---|
| 0–2 | no | 0 / 0 | 56 / 56 |
| 3–4 | no | 0 / 0 | 44 / 56 |
| 5–6 | no | 0 / 0 | 22 / 88 |
| 7 | yes | 0 / 88 | 0 / 88 |
| 8–9 | no | 20 / 0 | 0 / 56 |
| 10–13 | yes | 0 / 100 | 0 / 100 |

On 9680102 all 14 correct pairs uniquely minimize both costs.
A positive excess is the cost of fixing both bits minus the
unconstrained minimum at the specified step. A correct first
decision can cease to be part of the winning pair one step later.

## Reproduction

Use [974 setup](extend974-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/joint976.py "$D" "$HELD"
```

[Driver](joint976.py) requires native parity and exact reproduction
of [975](conditional975-results.md) single-bit costs by minimizing
over the other bit. Require this table and unique minima on both
horizons. Next count forms of agreement across separate recordings,
including ties and incorrect pairs optimal at neither horizon.

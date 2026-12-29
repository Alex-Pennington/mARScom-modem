# 925 · The four closer alternatives also lose on exact inputs

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/32f1a9bb8cf1da5e0a6e439b22f34a35ba400c92/SINDRI_STATUS.md)

**Retain all four correct symbols.** The native QR comparison and
independent fit agree on the four distinct closest alternatives
from [923](sites923-results.md). The other two had already been
scored in [917](positive917-results.md). No new receiver deliveries.
No weak exact positive tie here. Never compare absolute costs across
different masks.

| Seed | Symbol starts at bit | Reversed bit | Windows | Stock minus alternative |
|---|---:|---:|---:|---:|
| 9150101 | 102 | 104 | 590 | −67,623,303 |
| 9150101 | 186 | 191 | 565 | −62,479,655 |
| 9150101 | 552 | 557 | 505 | −58,262,145 |
| 9150102 | 150 | 155 | 507 | −57,432,378 |

The 52 to 60 competitor changes mask 8, the 16 to 17 competitor
changes mask 1. XOR scrambling preserves both masks. Scores in squared
PCM units. Keep open until a disjoint correct weak positive pair
tests the region occupied by the [wrong pair](observed921-results.md).

## Reproduction

Use [917 setup](positive917-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/near925.py "$B"
```

Require [driver](near925.py) exit zero, exact indices, counts and
directions, scores within one unit.

# 919 · Four ideal labels share a closest alternative for both leading bits

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/048b8713544dd060ca49894bbe353ac13123aea7/SINDRI_STATUS.md)

**Equal magnitudes can follow directly from the constellation.**
For ideal 12800US symbols, four of 64 labels share a nearest
competitor reversing both leading bits. That point changes no
other bit. All four yield equal unsaturated unit-variance
magnitudes. The other 60 have unequal distances even after
conversion to single precision.

| Ideal label | Shared competitor | All closest other labels |
|---|---:|---|
| 4 | 52 | 20, 52 |
| 16 | 32 | 32 |
| 32 | 16 | 16, 48 |
| 52 | 4 | 4 |

Indices after [XOR scrambling](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_tx.cpp#L22-L27).
XOR preserves the difference mask 48. Squared distance
0.055399745942. The [demapper](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L267-L286)
compares each bit separately. These are ideal coordinates only.
Received points can have different competitors. Do not estimate a
tie frequency from the label count.

## Reproduction

From modem root with the [889 pin](symbol889-results.md#reproduction)
in Git history, Python 3.12 and GCC 14.2, run

```sh
python3 -B tests/sindri/90/map919.py
```

Require [driver](map919.py) exit zero, exact labels and counts and
distance within 1e-10. Next check observed equalizer points at
symbol 155 across [911](arms911-results.md) and the matched control.

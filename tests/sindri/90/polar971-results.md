# 971 · Sign reversals and magnitude changes contribute nearly equally to the large reversal

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/413f7ed2552ff2307defe0333f32bf4b4bef5396/SINDRI_STATUS.md)

**Preliminary.** Moving from zero to −0.25 sample on 9680101
changes the 32-error rival's signed deficit by −3262. Reversals
supply −1622, same-sign magnitude changes −1604 and one change
involving zero −36. Against the six-error rival, sign reversals
oppose the improvement. A sign-only explanation fails.

| Seed | Rival errors | Initial to final deficit | Sign flips count / change | Same sign count / change | Zero count / change | Unchanged count |
|---|---:|---|---|---|---|---:|
| 9680101 | 32 | 1076 to −2186 | 17 / −1622 | 28 / −1604 | 1 / −36 | 2 |
| 9680101 | 6 | 202 to 22 | 3 / +250 | 6 / −430 | 0 / 0 | 1 |
| 9680102 | 32 | −6234 to −6308 | 5 / +34 | 32 / −108 | 0 / 0 | 11 |
| 9680102 | 6 | −1302 to −1306 | 1 / +14 | 5 / −18 | 0 / 0 | 4 |

The control uses the same XOR error patterns on a different exact
payload. Both imposed rivals remain worse. The counts concern
only coded positions where each rival and truth differ. Isolated
deficits cannot determine whether a third path would win.

## Reproduction

Reuse the [968](held968-results.md#reproduction) scratch inputs.

```sh
python3 -B tests/sindri/90/polar971.py "$HELD"
```

[Driver](polar971.py) checks each sum against full re-encoding
and the [970](rejoin970-results.md) deficits. Require exact table.
Next test all sites in the frozen interval without a truth mask.
No delivery claim.

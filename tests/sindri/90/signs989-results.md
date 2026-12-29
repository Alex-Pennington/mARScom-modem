# 989 · Equal sign weights turn three wrong preferences into ties and leave two wrong

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/503cad6c8d833cd9fd26c2133dfa4f70912ba8f9/SINDRI_STATUS.md)

**Reject equal weighting.** Count only positions at which the
two re-encoded paths differ. Positive contributions favor truth.
Set all nonzero magnitudes to one while preserving sign and zeros.
None of the five [988](support988-results.md) losses becomes a
strict preference for truth. Both rivals stay worse on all control
timings. This concerns pairwise ordering only.

| Seed / timing | Rival | Correct / wrong / zero signs | Positive / negative total | Soft gap | Equal gap |
|---|---|---|---|---:|---:|
| 9680101 zero | A | 6 / 6 / 0 | 804 / −858 | −54 | 0 |
| positive | A | 6 / 6 / 0 | 826 / −862 | −36 | 0 |
| negative | A | 6 / 5 / 1 | 702 / −276 | 426 | 2 |
| 9680101 zero and positive each | B | 4 / 6 / 0 | 348 / −550 | −202 | −4 |
| negative | B | 5 / 5 / 0 | 552 / −574 | −22 | 0 |
| 9680102 zero | A | 11 / 1 / 0 | 2176 / −10 | 2166 | 20 |
| positive | A | 11 / 1 / 0 | 2172 / −12 | 2160 | 20 |
| negative | A | 11 / 1 / 0 | 2038 / −10 | 2028 | 20 |
| 9680102 zero | B | 9 / 1 / 0 | 1330 / −28 | 1302 | 16 |
| positive | B | 9 / 1 / 0 | 1346 / −32 | 1314 | 16 |
| negative | B | 8 / 2 / 0 | 1316 / −10 | 1306 | 12 |

## Reproduction

Use [968 setup](held968-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/signs989.py "$HELD"
```

[Driver](signs989.py) requires exact full re-encoding against
the sparse sums for both scales. Require the table and 12 A
sites, 10 B sites. A zero weight could reflect cancellation.
Recover the separate repetitions to distinguish it from no evidence.

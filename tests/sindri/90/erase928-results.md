# 928 · Three separate erasures reverse the five-bit rival

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/228cb12310ee78c755e06ad9498f75aa7897dc64/SINDRI_STATUS.md)

**Single-coordinate sensitivity on one selected input.** The [926
rival](native926-results.md) differs from truth at 12 encoded positions.
Seven contributions favor the rival. Setting any one of 33, 55 or
57 to zero removes both emitted errors and restores the exact best
prefix. Each of these contributions alone exceeds the 98-unit cost
advantage. The other four interventions leave both errors in place.

| Local index in block 7 | Original contribution | Best prefix minus truth after | Emitted errors after |
|---:|---:|---:|---|
| 30 | −82 | −16 | 653, 656 |
| 33 | −142 | 0 | None |
| 48 | −36 | −62 | 653, 656 |
| 55 | −254 | 0 | None |
| 57 | −200 | 0 | None |
| 64 | −32 | −66 | 653, 656 |
| 65 | −54 | −44 | 653, 656 |

The three controls from [924](fresh924-results.md) retain exact
emitted and full-prefix decisions on all 21 interventions. Every
final state minimum is unique. Pinned C++ and independent Python
payloads agree. Decoder indices are LSB first. No EOM or admission
rerun. These are dependent replays using known errors to choose
coordinates. No evidence of a deployable repair. Next check if
the emitted and full paths alone expose any of the three sites
without consulting truth. Preserve all prior vetoes.

## Reproduction

Use [924 setup](fresh924-results.md#reproduction) then run

```sh
python3 -B tests/sindri/90/erase928.py "$D" "$FRESH"
```

Require [driver](erase928.py) exit zero and exact table and controls.

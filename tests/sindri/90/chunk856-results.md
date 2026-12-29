# 856 · An unmarked step passes with 38 incorrect bits on both paths

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/27bcea090ac4b058560cd3228909b6ae2d7f10b9/SINDRI_STATUS.md)

**Reject confinement to bit 1799.** On 8560102 the ±10 ms offsets
from +3780 ms gave the same 38 wrong positions in record 10,
bits 1808–1909. Every record passed, as did both final decoders.
File and stream bytes match on each and across shifts. The 269-byte
payload deliberately lacks a marker. The additional padding byte
is expected here. This is corruption of intended data, distinct from
the missed marker in [846](overrun846-results.md). Confirm caller
exposure separately. One affected payload with paired timing changes.

| Seed / sigma | Shift ms | First wrong bit | Stock stream / file errors | Record 10 dB | Both |
|---|---:|---:|---:|---:|---|
| 8560101 / 900 | 3770 | 1800 | 96 / 94 | 0.262496 | reject |
| 8560101 / 900 | 3790 | 1800 | 95 / 93 | 0.262490 | reject |
| 8560102 / 9000 | 3770 | 1808 | 38 / 38 | 0.903989 | accept |
| 8560102 / 9000 | 3790 | 1808 | 38 / 38 | 0.903804 | accept |

All four paired dips passed with exact payloads. No invented end
in either path or original replay. The offline replay cleared all
decided errors through feeds 11 and 12 on both seeds without changing
records 0–9. No new errors. The final 26 payload bits are outside
that replay comparison. No delivery gain. Check unmodified caller
bytes and matched controls before inferring more.

## Reproduction

Use the [850 build](unmarked850-results.md#reproduction) and run

```sh
python3 -B "$p/chunk856.py" "$d/build846" capture "$d/build847" > "$d/856"
python3 -B "$p/chunk856.py" "$d/build846" "$d/856"
```

The [driver](chunk856.py) checks distinct inputs and attributes each
wrong bit to its emitted byte's pass flag. Require the exact table
within 0.00001 dB and zero new errors or moved markers.

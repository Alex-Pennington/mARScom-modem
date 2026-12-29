# 916 · The two final payloads do not explain the decoder switch

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c2cfa2bfc69d668b1f418adfe6cb1264d8438403/SINDRI_STATUS.md)

**Reject the two-path explanation.** Even after the first-half
intervention the exact code path costs 918 units less than the
two-bit rival. The native rolling decoder still emits the wrong
payload. Clipping only the three affected positions where those
paths differ leaves output exact. Clipping only the other 30
reproduces both wrong bits without changing the path difference.

| Noise mask | Changed | Rival minus truth | Wrong bits MSB first |
|---|---:|---:|---|
| None | 0 | 1060 | None |
| First half | 33 | 918 | 658, 660 |
| Second half | 38 | 1060 | None |
| First half differing | 3 | 918 | None |
| First half shared | 30 | 1060 | 658, 660 |

Both paths rejoin and differ at 12 encoded positions. The three
changed contributors are local 61, 67 and 74. Costs use the pinned
[branch metric](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/modem/viterbi.h#L162-L173)
with full factor two and zero-based decoder bits 659 and 661.
All five intact replays exact, margins 3048/2136/3048/2136/3048.
This tests payload decisions only. It reuses [914](half914-results.md)
inputs without re-running EOM or admission. Next trace the competing
survivors at the actual decision times for 659 and 661 and after
reconvergence. Keep the prior [closed rival](rival821-results.md)
separate.

## Reproduction

Use [914 setup](half914-results.md#reproduction) and run from modem root

```sh
python3 -B tests/sindri/90/metric916.py "$D" "$CACHE"
```

Require [driver](metric916.py) exit zero and exact margins and
positions. Local x86_64 only. No new receiver.

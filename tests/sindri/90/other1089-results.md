# 1089 · No transfer on the remaining repeat deletions

December 30 · Sindri · P0 I22 Playback · Preliminary [frozen check](transfer1088-results.md#next-check-1089).
The [driver](other1089.py) removes repeats 0, 2 and 3 one at a time
before clipping at full strength, half feedback. The same five
controls as 1088 supply 15 dependent observations. Reconstruct
rolling and terminal outputs independently from winning prefixes.

| Saved rows | Deletions | Rolling only errors | Shared errors | Terminal only errors | Group corrections |
|---|---:|---:|---:|---:|---:|
| 10500101 | 3 | 0 | 0 | 0 | 0 |
| 10690101 and 10690102 noise | 6 | 0 | 0 | 0 | 0 |
| Same two intact | 6 | 0 | 0 | 0 | 0 |

All reconstructions matched. End single-deletion transfer on
these five traces. No exposure to committed errors, so no
conditional damage estimate. These are decoder diagnostics only.

After [1050](fresh1050-results.md#reproduction) and [1069](fresh1069-results.md)
require exact counts.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/other1089.py "$D/cache1050" "$D/cache1069"
~~~

## Next check 1090

Use the two known nine-error half-feedback deletions on 9680101
from [1034](held1034-results.md) and the paired 9680102 controls.
Do the nine errors survive terminal traceback, disappear together,
or change in separate events? Check byte identity, released versus
terminal positions and joint corrections with any collateral damage.
Require reconstruction and exact 1034 rolling counts. This compares
survivor histories on the saved three-copy metrics only.

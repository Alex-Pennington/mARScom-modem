# 794 · Shortening by one byte advances clean release but not damaged release

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/19f04b01704fe4d262b675360c650110e8642886/SINDRI_BACKLOG.md)

**Preliminary. No marker-first miss demonstrated at +3900 ms.**
With 1946 decisions after 11 blocks, a marker starting at 1912
fits in the decided whole bytes. One starting at 1920 does not.
All four 239-byte intact/dip streams emitted the final record at
11 blocks. All four 240-byte controls needed 12. Both paths passed
all controls exactly. The eight step/ramp streams lost the marker,
so the early return could not suppress a window 9 repair there.

| Seed | Length | Step file / stream errors | Ramp file / stream errors |
|---|---:|---|---|
| 7940201 | 239 | 32 / 38 | 35 / 35 |
| 7940201 | 240 | 47 / 50 | 40 / 40 |
| 7940202 | 239 | 33 / 41 | 42 / 40 |
| 7940202 | 240 | 32 / 49 | 55 / 55 |

Only the last step passed on both paths. Stock stream returned 270
bytes on all eight turns. File returned the requested length on
steps and 270 bytes on ramps. Count errors over the requested prefix.
This is another instance of [783](length783-results.md). Offline
replay cleared all 348 stream prefix errors with correct markers,
no prior edits, new errors or losses. Keep all eight outside #95.
A repaired prefix cannot validate 270 emitted bytes.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/order794.py . ../cluster783
```

[Driver](order794.py) uses the same first 239 payload bytes within
seed, sigma 900 and identical noise samples at both lengths. The
waveforms differ near the end. It checks unmodified native outputs
against the observer. For a stream stopping after 11 blocks with a
marker, only the frozen replay input dimension check changes. No
block is synthesized. The final independent interval trial ignores
the width cutoff to measure opportunity and never grants acceptance.

Require 16 rows. Read seed, length, treatment, file success, bytes
and errors, stream success and bytes, [786 releases](late786-results.md)
from record 9, marker after 11 blocks, stock tuple, replay actions,
replay tuple, window 9 optimum (bounds, cost, prior changes and
trial marker at 11 blocks), then trial tuple. Each tuple gives prefix
errors, new errors, marker and wrong passing payload records.
Move onset 100 ms earlier to challenge a less damaged marker.

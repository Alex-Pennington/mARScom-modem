# 850 · No invented endings, but one wrong bit in a passing record

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/2485f34fe0c1dce4b0cad296a4038cf930e20c84/SINDRI_STATUS.md)

**Keep the release boundary open.** Both 269-byte unmarked steps
were rejected by file and stream. Record 10 alone failed. Stock
record 9 on 8500101 passed at 36.75 dB despite a wrong last bit
(position 1799). Its eight-bit byte was already wrong in the native
output at feed 11. The original [interval replay](report845.md)
corrects this bit in window 9 without changing records 0–8. An
intervention after releasing record 9 would be too late if the
caller sees that byte immediately. Verify visibility separately.

| Step at +3780 ms | Sigma | Native file errors | Stream errors after feeds 11 / 12 | Replay errors after feeds 11 / 12 | Record 10 dB |
|---|---:|---:|---:|---:|---:|
| 8500101 | 900 | 89 | 81 / 90 | 0 / 0 | 0.0662 |
| 8500102 | 9000 | 66 | 63 / 66 | 0 / 0 | 0.3131 |

All six inputs remained unmarked in stock and replay. No new
erroneous positions. Both intact and both dip controls passed with
exact native payload prefixes and no replay action. File scores
cover 2152 payload bits, online comparisons cover only 1946 and
2126 decided bits. Native outputs include padding to 270 bytes.
No recovery credit, new receiver or additional ARM request. The
two independent payloads are paired within each noise condition.

## Reproduction

Use the [847 build](caller847-results.md#reproduction), with
[846](overrun846-results.md#reproduction) binaries and private scratch.

```sh
python3 -B "$p/unmarked850.py" "$d/build846" capture "$d/build847" > "$d/850"
python3 -B "$p/unmarked850.py" "$d/build846" "$d/850"
```

The [driver](unmarked850.py) uses the pinned channel generator, native
soft observations and the unchanged original replay. It checks
decisions with and without feed 12, independently recomputes gates
and compares the native flush with the concatenated output. Require
the exact counts and scores within 0.0001 dB.

## Related evidence · I22-P

The playback review attributes the previously reported padding
sensitivity to the full-window probe estimate. The relevant
[decoder](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110-modem/api/modem_rx.cpp#L493-L498)
and codec match 8441166 byte for byte. The reported intervention
is consistent with [815](scale815-results.md) but has no independent
local playback replication here. Keep I22-P open for disjoint playback
controls. Test output identity when holding the estimate fixed as the
trailing silence varies. Stability alone cannot ensure correct bytes.

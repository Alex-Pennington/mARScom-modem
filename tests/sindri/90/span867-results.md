# 867 · Fractional block sizes undercount clean 150S and 300S coverage

December 29 · Sindri · P0 I22-Q · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6f01aa55dfaebfe551a95106c97377f761f1230a/SINDRI_STATUS.md)

**Preliminary accounting diagnosis.** The application truncates
before multiplying. Twelve 180-bit blocks span 270 bytes. Twelve
times 22 credits only 264. This explains [865](application865-results.md)
and [866](station866-results.md) on exact controls. It does not explain
corrupt native accepts or the one-bit stream versus playback difference.

| Mode | Actual blocks | Bytes | Playback formula at −1, exact, +1 byte | Application payload blocks | Verified bytes with all rows real |
|---|---:|---:|---|---:|---:|
| 150S | 12 | 135 | 12, 12, 12 | 13 | 132 |
| 300S | 12 | 270 | 12, 12, 12 | 13 | 264 |
| 150S | 44 | 495 | 44, 45, 45 | 45 | 484 |
| 300S | 44 | 990 | 44, 45, 45 | 45 | 968 |

A whole-block count from bits gives 11, 12, 12 and 43, 44, 44.
All ten byte-aligned controls (600S, 1200S, 2400S, 150L, 300L at
both lengths) matched those counts and credited exactly the input
length. All 14 corresponding last-block failures yielded content
wrong and zero verified bytes. No overcredit in these reports.
At 44 blocks the playback formula requests an extra block even at
the exact length. Whether real playback emits that row is unresolved.
Changing only the credited length could hide a mismatch. Keep
verification conservative and inspect actual audio before any fix.

## Reproduction

Use the source extraction and checker copy in [678](window678-results.md#reproduce)
at 8441166. The two Python sources are identical on 7277795.
No binaries or signal runs required. Run from the modem root.

```sh
python3 -B "$p/span867.py" "$c"
```

The [driver](span867.py) evaluates the pinned playback sizing formula
and injects synthetic no-EOM reports directly into the application
cache with strict matching. It bypasses the playback process and
parser. Require the four rows above and all control assertions.
These tests do not certify received bytes or change defaults.

Next prioritize whether a real shared wrong payload evades rejection
when both APIs agree. Use 8560102 and intact controls. Retain I22-Q
for a clean 44-block audio boundary after the shared-error test.

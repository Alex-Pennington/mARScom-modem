# 859 · The 300S offline replay preserves the final 26 payload bits

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/75d64e6231b8dca8d964b7a03c3fcba72036e322/SINDRI_STATUS.md)

**The observed error is already present before flush.** On the
[857](pins857-results.md) fresh steps, the original offline replay
corrects the prefix by feed 11. Flushing the same edited history
preserves all 2152 payload bits and eight padding zeros. Stock also
had the correct tail. Neither the native output nor the replay
indicates a marker. No change to actual delivery. Keep the receiver
integrity issue open.

| Step | Stock errors at 1946 / 2126 / 2152 bits | Replay errors | Native verdict | Window 9 interval |
|---|---|---|---|---|
| 8570101 | 64 / 64 / 64 | 0 / 0 / 0 | reject | [700,891) |
| 8570102 | 67 / 67 / 67 | 0 / 0 / 0 | accept | [700,847) |

All five unmarked controls in the 857 log stayed exact without
action. No edits to records 0–8, new errors or false endings.
The first two horizons are online decisions. The last uses flush
only for measurement. These are two previously seen payloads and
the original selector already submitted for ARM. No change to
the failed [#99 decision](report845.md). A subsequent stress test
should check marker-like valid payloads under the same disturbance.

## Reproduction

Use [857](pins857-results.md#reproduction), then run

```sh
python3 -B "$p/tail859.py" "$d/build846" "$d/857"
```

The [check](tail859.py) compiles the native decoder at 7277795,
matches every stock byte, checks the independent online prefix and
the full edited path after flush, and verifies the expected absence
of a marker. Require the exact table, zero control changes and no
additional bits outside the expected padding.

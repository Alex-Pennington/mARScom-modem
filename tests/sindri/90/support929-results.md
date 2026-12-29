# 929 · Comparing receiver paths exposes one of three effective coordinates

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f836dbb56d0c203289f217bea4da4172106bb549/SINDRI_STATUS.md)

**Partial coverage only.** On 9240101 the emitted and terminal
payloads differ at decoder bits 645, 647 and 649. Both paths
share wrong bits 653 and 656. Re-encoding the two paths exposes
local indices 30, 31, 33, 36, 45, 46, 47, 48, 50 and 51. Of the
three effective interventions in [928](erase928-results.md), only
33 is in this set. The set cannot identify a safe edit.

| Input | Emitted errors | Terminal errors | Differing coded positions |
|---|---:|---:|---:|
| 9240101 noise | 2 | 5 | 10 |
| 8080114 padded noise | 2 | 0 | 12 |
| Six exact controls | 0 | 0 | 0 |

Fixed 1920-bit length. Neither truth nor a failure label enters
set construction. The final best path at 1919 and the terminal
path after all combined values agree on the entire payload in
all eight captures. Earlier replay used the former. No change to
output. These are selected cases and dependent cuts, not evidence
that agreement is safe. Next score each untested single erasure in
the two sets. Reuse prior measurements, track added errors and
veto an unrestricted search on any new wrong bit.

## Reproduction

Reuse [924](fresh924-results.md#reproduction), [914](half914-results.md#reproduction)
and [920](stock920-results.md#reproduction) temporary captures.

```sh
python3 -B tests/sindri/90/support929.py "$FRESH" "$CACHE" "$SHORT"
```

Require [driver](support929.py) exit zero, exact table, coverage
33 alone and no differences outside block 7.

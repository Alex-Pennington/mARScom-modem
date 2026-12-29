# 930 · Four of 22 individual erasures introduce new wrong bits

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/eece1c092f6a89655453f48be6cd99342d0fcb87/SINDRI_STATUS.md)

**Reject unrestricted erasure of path differences.** Both cases
have at least one exact alternative, but the [929 set](support929-results.md)
also includes interventions that increase corruption. The worst
case changes a two-bit miss to 13 wrong bits. No alternative was
delivered or passed through admission.

| Selected input | Exact | Partial | Same errors | Added errors |
|---|---|---|---:|---|
| 9240101 noise | 33 | None | 6 | 31, 36, 45 |
| 8080114 short noise | 58, 72 | 70 | 8 | 61 |

Entries except the same-error counts are local coded indices.
On 9240101, index 31 adds two errors, 36 and 45 each add three.
On 8080114, 61 adds eleven. Index 70 leaves decoder bit 661 wrong.
Reuse [928](erase928-results.md) at 30, 33 and 48 on 9240101.
The 19 new replays plus three retained measurements cover all
22 coordinates. These are dependent counterfactuals on two selected
failures. No field rate. The six exact controls have empty sets.
Next classify the measured outcomes by which path the erased
contribution favors. No threshold fitting or new replays.

## Reproduction

Use [929 setup](support929-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/erase930.py "$D" "$FRESH" "$SHORT"
```

Require [driver](erase930.py) exit zero and exact table. The short
input is padded after the last payload decision for compatibility
with the fixed-length replay reader. All indices use block 7.

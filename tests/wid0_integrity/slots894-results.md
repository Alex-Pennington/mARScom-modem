# 894 · Gains span at least three lengths, but order remains unresolved

December 29 · Sindri · P0 W39/I20 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/dcb0203e010187c047db9c145055c60f48eb194d/SINDRI_STATUS.md)

**Bounds from published counts only.** No single payload length
can account for more than 79 of 108 reported primary gains. At
least 42 gains fall outside the loss length, and at least 67
outside the joint length and execution order of [loss 4806902](order523-results.md).
The [controller table](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229)
alone permits all gains to fall on either order. This is the
execution order of stock and P, distinct from the order of random
draws in waveform generation. No evidence of an order effect.

| Lane | Cells with gains | Gains | Same 17 bytes | P first | Both | Most at one length | Fewest lengths |
|---|---:|---:|---:|---:|---:|---:|---:|
| ARM64 | 48 | 62 | 0–37 | 0–62 | 0–26 | 47 | 3 |
| x86 | 36 | 46 | 0–29 | 0–46 | 0–15 | 37 | 2 |
| Pooled | 84 | 108 | 0–66 | 0–108 | 0–41 | 79 | 3 |

Each bound is separate. Reserve the reported ARM loss before assigning
gains. In a cell with n free slots, h matching and g gains, fill the
nonmatching slots first for the minimum max(0, g−n+h), or matching
slots first for the maximum min(g,h). Sum over platform cells. To
bound distinct lengths, enumerate sets in increasing size until one
provides at least g slots in every cell. Remaining labels can fill
any unused slots under these margins. No individual outcomes inferred.
No tuning. L remains rejected pending the separate integrity work.

## Reproduction

Use the [874 inputs](strong874-results.md#reproduction-and-limits).
The [audit](slots894.py) checks the reviewed table and excludes
smoke, pilot, bridge and other nonprimary cases. The [tests](test_slots894.py)
check exhaustive small allocations, the loss reservation and all
20,720 primary generator lengths against the C++ generator without
running a decoder. The generator header and worker match the
[study source](https://github.com/Alex-Pennington/mARScom-modem/tree/cfe6fb9130ac96556e3358390fef26f396f9be6f).

```sh
cd tests/wid0_integrity
python3 -B slots894.py "$PUBLIC_COMMENT_8020589229"
python3 -B -m unittest test_slots894 test_cells876 test_transfer875 test_strong874 test_bridge726 test_pool_gate test_payload_audit
```

Require the table exactly and all 21 tests passing. Next check actual
membership after [876](cells876-results.md) on authenticated exports.
Raw results, carry-over lineage and per-case payload verification
remain outstanding. This calculation cannot replace the frozen gate.

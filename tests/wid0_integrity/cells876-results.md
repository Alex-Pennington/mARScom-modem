# 876 · Reconcile strong wrongs against all public WID 0 cells

December 29 · Sindri · P0 W39 / I20 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c707959e7ca6f8e9177082909789f38ced5f768a/SINDRI_STATUS.md)

**Instrumentation only.** The [pinned public CSV](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229)
matches all 240 cell sizes per architecture, 11,184 ARM64 and
11,168 x86 rows including controls. The x86 pilot contributes one
excluded case to each of 16 cells. The gate's all-case cell totals
include this pilot. Its primary counts already exclude it.
Neither the public table nor the tests below verify private receipts.

The [new check](cells876.py) validates each snapshot against the
final digest, runs the unchanged gate, checks the same bytes again,
and compares each stock/P/L transition with the pinned table.
For strong wrongs it distinguishes unidentified returns, wrong ends
and aligned bit errors. Equal categories can hide changed payloads.
The [tests](test_cells876.py) include a changed wrong payload at
the same end, a missing slot, an altered cell, pilot exclusion
and refusal of invented data under the real pins. All 17 tests
passed locally on Python 3.12 and GCC 14.2.

```sh
cd tests/wid0_integrity
python3 -B cells876.py "$PUBLIC_COMMENT_8020589229"
python3 -B -m unittest test_cells876 test_transfer875 test_strong874 test_bridge726 test_pool_gate test_payload_audit
```

Only after authenticating both exports, worker pins and request
lineage per [726](bridge726-results.md#private-verification-still-blocked),
including retry and carry-over evidence, use a private scratch directory.

```sh
TMPDIR="$PRIVATE_DIR" python3 -B cells876.py "$PUBLIC_COMMENT_8020589229" "$ARM_EXPORT" "$X86_EXPORT" > "$PRIVATE_DIR/cells.json"
```

Keep output private. Require all cells, all four [strong
wrongs](strong874-results.md) and separate inspection of all shared
differences. The program cannot authenticate origin or account for
unrecorded audio hashes. W39 stays blocked. L remains rejected.

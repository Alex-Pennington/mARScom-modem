# 927 · The reported WID 0 gains require at least 25 platform batches

December 29 · Sindri · P0 I20 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/36f4516f0fc7cf7e2fbd476b1b7f7cdc5079e671/SINDRI_BACKLOG.md)

**Bounds on reported counts only.** Given the [controller cells](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229)
and [frozen allocation](POOL_ENDPOINT.md), all 108 primary gains
can fit into 25 platform batches. They can also occupy 108 different
batches. Neither endpoint is an observed allocation. Nothing here
establishes worker independence or resolves the acceptance failure.

| Platform | Primary pairs | Gain cells | Gains | Minimum batches | Maximum batches |
|---|---:|---:|---:|---:|---:|
| ARM64 | 10368 | 48 | 62 | 13 | 62 |
| x86_64 | 10352 | 36 | 46 | 12 | 46 |
| Both | 20720 | 84 | 108 | 25 | 108 |

Exclude the pilot, smoke, bridge and controls. Reserve ARM64 seed
4806902 in batch 0431 for the reported exact loss. Count a batch
on each platform separately. In the remaining roster no batch
contains two slots in the same gain cell. A lower bound follows
from choosing cells that never occur together in any available
batch and summing their gain counts. A matching set of batches
provides enough slots in every cell, proving that lower bound
attainable. Different cells use distinct slots. For the upper
bound, match every reported gain to a separate eligible batch.
Check all three integer witnesses directly after optimization.
Other outcomes can occupy the remaining free slots.

## Reproduction

Use the unedited public comment as in [894](slots894-results.md#reproduction-and-limits),
Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.

```sh
cd tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B batches927.py "$PUBLIC_COMMENT_8020589229"
python3 -B -m unittest test_batches927 test_slots894 test_cells876 test_transfer875 test_strong874 test_bridge726 test_pool_gate test_payload_audit
```

Require the [bounds](batches927.py) exactly and 27 passing tests,
including [invalid certificates](test_batches927.py). Witness choices
may vary. Once authorized exports arrive, run the [private gate](bridge726-results.md#private-verification-still-blocked)
and reconcile actual membership to these limits. Keep factor 2,
the rejection and all integrity protections unchanged.

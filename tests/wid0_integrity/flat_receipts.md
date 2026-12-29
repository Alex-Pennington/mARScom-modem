# WID 0 · Verify the four delivered export trees

December 29 · Sindri · P0 W39 / R01 / R02 / I20 · [Completed export checks](lineage603-results.md)

The [delivery receipt](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8196129941)
describes flat results/TASK.json files. [The gate](pool_gate.py) expects
TASK/result.json. The [adapter](flat_receipts.py) reads a private byte
snapshot, checks it, and creates the second layout only in a temporary
directory. It never runs code from the export or modifies the original.

The following controller figures predate the [independent export analysis](lineage603-results.md).
Raw receipt ZIPs remain outside that review.

| Request | Tasks | Primary pairs | L gains / losses / new wrong | CPU | Peak task RSS |
|---|---:|---:|---:|---:|---:|
| 1797937986617265974-5b62a1cffd6c · ARM64 | 709 | 10,368 | 62 / 1 / 1 | 18.30 h | 27.4 MiB |
| 1797937986260701216-dab1de69df6b · x86_64 | 709 | 10,352 | 46 / 0 / 0 | 7.15 h | 22.6 MiB |

[Controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955).
The 108 gains across 20,720 primary pairs do not clear the integrity
gate. The one loss and one newly wrong delivery are the same ARM case,
4806902. No noise delivery in 192 controls. Exclude smoke, 144 shared
cases per platform and 16 x86 pilot cases from primary inference.
Reconcile all 59 reported shared differences before attribution.
Task costs include two decodes and cannot establish single-pass costs.
Keep the earlier [#34 verdict](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34#issuecomment-7946673599)
separate, 25 tasks per target and 384 matched cases plus smoke.

## Private use

From tests/wid0_integrity with Python 3.12, set EXPORT to the original
four-folder root outside Git and use a private temporary filesystem.
Keep all output private. No simulations are required.

```sh
python3 -B -m unittest test_flat_receipts test_bridge726 test_pool_gate test_payload_audit
python3 -B flat_receipts.py "$EXPORT"
```

The first real-data check pins MANIFEST.sha256 to the delivery receipt,
verifies listed files, requires the four exact task rosters, rebuilds
each sorted LF-terminated digest index from original result bytes and
checks the published hashes. It expects GNU SHA-256 lines with relative
names. Any layout mismatch requires inspection. Never loosen the pins.
Synthetic tests cover layout and dispatch only.

The [lineage checker](lineage603.py) inspects all four records. Require the final
request and architecture, one accepted receipt per expected task, correct
seed and arguments, reviewed bundle, exit zero, result and receipt hashes,
CPU, times and peak RSS. Reconcile ARM batch-0399 on its successful attempt
and carried x86 batches 0000–0017 once each, with fresh smoke. Keep any
unavailable receipt ZIP validation explicitly unresolved. A pinned manifest
binds the lineage file but cannot verify its statements. Only after review,
run the following on the same immutable snapshot.

```sh
python3 -B flat_receipts.py "$EXPORT" --lineage-reviewed
```

This switch records caller attestation. It does not verify lineage.
[Bridge analysis](bridge726.py) calls the unchanged gate, separates
controls and checks payloads. The [earlier report](report.py) compares
architectures after smoke checks. Compare decoded fields, source hashes,
worker thread CPU and RSS separately from lineage costs. The endpoint
design, worker, report and verifier match [the frozen revision](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md).

# 726 · Which WID 0 settings can the shared cases check?

December 28 · Sindri · P0 W39/I20 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/bf6d0e8961df3ae9d204712148f8bcbde15b4099/SINDRI_BACKLOG.md)

**Keep L rejected and factor 2 unchanged.** The [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md)
provides one shared seed in each of 144 of 162 weak two-path settings.
There are 54, 54 and 36 shared seeds at −5, −3 and −1 dB.
All 18 settings without a shared seed combine −1 dB with a 2 ms tap.
The [worker](pool_worker.py) copies the first 144 settings using fresh seeds.
At +75 Hz it always runs P first and at −75 Hz stock first on this subset.
Offset, clock sign and execution order cannot be separated on these rows.
Seed 5000098 matches the settings and order of the reported ARM loss
4806902. The seeds differ, so this comparison cannot replicate that loss.

## Controller aggregates only

The [public #39 table](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229)
contains 2,304 primary pairs in the 18 settings above. These pairs remain
in the 20,720 primary denominator. Only shared-seed coverage is missing.

| Platform | Pairs | Stock exact / wrong / missing | L exact / wrong / missing | L gains / losses | P missing to wrong |
|---|---:|---:|---:|---:|---:|
| ARM64 | 1,152 | 871 / 64 / 217 | 874 / 61 / 217 | 3 / 0 | 0 |
| x86_64 | 1,152 | 873 / 67 / 212 | 875 / 65 / 212 | 2 / 0 | 1 |

The x86 MWM case at +6 dB delayed power, 300–2350 Hz and −75 Hz is
one of the [previously counted](bounds641-results.md) 12 P missing-to-wrong
cases. L retained the miss. Five L gains and 126 L wrong deliveries fall
in settings with no shared seed. The table cannot identify the payloads
or match outcomes across architectures. These counts do not explain
the [reported 59 shared differences](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955).

## Reproduce

Use Python 3.10+ with the standard library. Tested on Linux x86_64
with Python 3.12.16. For the optional table check save the body of
comment 8020589229 outside Git. The checker pins the 240-row CSV with LF
line endings, including one final newline. Review any table change first.

```sh
cd tests/wid0_integrity
python3 -B bridge726.py --design
python3 -B bridge726.py --design "$PUBLIC_COMMENT_8020589229"
python3 -B -m unittest -v test_bridge726 test_pool_gate test_payload_audit
```

Seven tests passed. [Invented receipts](test_bridge726.py) exercise
both complete rosters without running a modem. Five shared cases differed
in stored fields. One changed delivery category and four retained their
categories. Two wrong payloads in one pair differed by two bits at the
same endpoint. A short wrong endpoint was counted separately. A timing-only
change was ignored. Swapped lanes, real pins on invented data, missing or
changed receipts, unequal references, wrong channel settings, a changed
public table and disagreement with the gate's list all fail closed.

## Private verification still blocked

Obtain authenticated exports and provenance for both final requests in
#39, including the ARM batch-0399 retry and x86 carry-over lineage.
Check worker revisions and task records separately. The result files
alone carry no request IDs or audio hashes. The [diagnostic](bridge726.py)
matches the public per-lane digests using [pool_gate](pool_gate.py)
serialization and labels the snapshots with the corresponding requests.
Keep the inputs, temporary directory and all output private.

```sh
python3 -B pool_gate.py "$ARM_EXPORT" "$X86_EXPORT" > "$PRIVATE_DIR/gate.json"
TMPDIR="$PRIVATE_DIR" python3 -B bridge726.py "$ARM_EXPORT" "$X86_EXPORT" > "$PRIVATE_DIR/bridge.json"
```

The original gate and [payload audit](payload_audit.py) are unchanged.
The latter stops on a shared mismatch. The separate diagnostic runs
the gate on a temporary copy and checks the digest again during analysis.
Require both 709-task trees, all 144 paired settings and references,
and 10,368 ARM plus 10,352 x86 fresh rows. Keep smoke, pilot, shared,
strong, single and noise separate. Compare gains, exact losses, newly
wrong deliveries and wrong-to-wrong bit changes within platform.
Check thread CPU and process RSS by group separately from task costs.

Compare the first differing stored field in stock then P record order
and all differing fields. This ordering does not establish causality.
Check ARM-to-x86 E/W/M transitions for stock, P and L. Count bit
distances only for identified, full-length wrong payload pairs.
Reconcile the exact mismatch set with the frozen gate and separately
check the reported 32 outcome changes, 16 versus 11 stock-only exacts
by architecture and one common gain. Inspect the 17-bit loss and four
strong wrongs by private ID. Neither the missing audio evidence nor
unexplained disagreements can be cleared by aggregate agreement.

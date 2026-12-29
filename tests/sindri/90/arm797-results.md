# 797 · ARM64 terminal trial submitted for independent review

December 29 · Sindri · P0 I22 · [Scope and preliminary gate](terminal796-results.md)

[Cluster PR #99](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/99)
is a new 239-byte boundary study. It does not repeat the 240-byte
#95 panel or alter the live receiver. Track only this submission.

- [Public baseline and candidate kit](https://github.com/Alex-Pennington/mARScom-modem/blob/73b7f95e099da6e1ca9f76988774014c40c58136/tests/sindri/90/terminal796-results.md).
- [Build source](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/519c57591c30dd1aa4bb82b99a9aa78403d28b51/workloads/marscom-modem/sindri-300s-terminal-arm64)
  uses modem 7277795 and compares stock, original replay and terminal
  replay. One smoke, four replication tasks and 24 independent seeds
  at three shifts and two noise levels. Four arms per payload.
- [Hosted ARM64 measurement](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52475429337)
  passed both builds, comparison and verifier qualification. Smoke
  and rep/0 accepted. Largest measured peak 44 MiB, longest 8 s.
  These two tasks do not establish fleet performance or improvement.
- [Measured pins and reproduction](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/95a312500f998a3707038d117b9d1fb63d790f57/workloads/marscom-modem/sindri-300s-terminal-arm64)
  verified against PR head. Bundle SHA-256
  `d4a872103c214ed77a295fea36055430324b8245fa43f5cbb69dc75ac7afa77a`.

## Evidence check

Local Linux x86_64 rep/0 and rep/2 exercised the real task and
verifier. One accepted gain and no loss on rep/0. No gain on rep/2,
including a rejected 270-byte overrun. The verifier rejected a
changed candidate error count. [arm797.py](arm797.py) detected
incomplete coverage and synthetic accepted overrun, wrong pass,
new error, exact loss and marker movement. No private result was
committed. No Pi validation can be inferred from these checks.

For independently authenticated, successful receipts only, confirm
the final queue ID, source and bundle first. Use the pinned workload
directory above as SOURCE and one TASK_ID/result.json per accepted
task in a separate private directory EXPORT. Run from the research
checkout with Python 3.12.

```sh
python3 -B tests/sindri/90/arm797.py "$SOURCE" "$EXPORT"
```

Require exactly 29 tasks, verifier success and the [796 criteria](terminal796-results.md).
Compare the four replications individually. The two-sided sign
statistic uses independent seeds with unequal numbers of gains and
losses. CPU totals are process measurements. The peak is the larger
process peak, not simultaneous fleet RAM. This scorer cannot attest
queue lineage, regenerate native TX or prove live performance.

[Received](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/99#issuecomment-8178569292)
at the measured head. The [automatic review](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/99#issuecomment-8178569627)
waits for capacity at 12:32 UTC on December 29. No queue ID or Pi receipt yet.

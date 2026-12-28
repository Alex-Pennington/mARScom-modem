# 695 · ARM64 validation of the 300S interval replay

December 28 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1f38838b370d1a6e14ae8ce45dbfa8bf98ebaf77/SINDRI_BACKLOG.md)

[694](windows694-results.md) is a preliminary full-window offline
comparison. Six wrong accepted streams became exact in replay on four
x86 payloads. An additional erroneous but rejected input stays rejected.
The test holds native acceptance fixed. It cannot establish a gain for
a live implementation, address missing-marker LAST (I16) or resolve
false EOM (I15). It does not alter stock, the file path or probe recovery.

## Validation design

[Workload](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/51d2c4d72eed8e5a5351b42e2850207237a2bf66/workloads/marscom-modem/sindri-300s-interval-arm64)
uses stock 8441166b4dd64f29d19ceba52734959649945981 with observation
hooks and the frozen shadow. Count 37 unique tasks. Exclude smoke, keep
four replication seeds and one sizing seed (fresh/15) separate from
31 held-out seeds. Each seed yields paired full, step, ramp and dip
observations. Score 124 held-out arms clustered by payload, never as
124 independent trials. Compare each replication to the 694 table.

Local verifier checks covered one valid and five invalid smoke cases.
On the x86 rep/3 control the stream had 63 wrong bits before replay,
48 of them on a rejection. After replay it had zero, with three accepted
and one rejected. Missing arm, modified error count, altered waveform
digest and changed rejection each failed verification. The scorer refused
incomplete coverage and detected injected early-release and marker errors.
These checks exercise instrumentation only.

## Private analysis

First match the request, run, revision, architecture, bundle, successful
exit status, attempts and per-task identities. Reconcile retries before
creating a private directory with one TASK_ID/result.json per task.
Use only verified exports. From the modem repo with Python 3.12,
set JOB to the pinned cluster workload directory and EXPORT to the
private canonical directory. Keep output and receipts outside Git.

```sh
python3 -B tests/sindri/90/arm695.py "$JOB" "$EXPORT"
```

[Scoring](arm695.py) pins both verifier files, rechecks all rows and
summarizes unchanged acceptance, file results, stream bit errors,
passing records, prior vetoes, CPU seconds and largest individual
process RSS. Count gains only on accepted exact payloads at the true
marker. Require at least one held-out gain, no exact losses, new wrong
bits, wrong releases, wrong accepted payloads or changed markers.
Rejected input stays rejected. Inspect prior vetoes and every disagreement
by arm, shift and noise level. The two-sided sign test treats each seed's
net exact change as one direction and excludes ties. Small fixed strata
limit inference. Process RSS omits concurrent sums. Compare against
controller costs separately. Verifying the replay from returned soft
inputs cannot independently certify the native front end or TX waveform.

## Submission

[PR #95](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/95)
at [211e365](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/211e365360955793deed50b6ce9a54fa89016d1d/workloads/marscom-modem/sindri-300s-interval-arm64)
pins source 51d2c4d72eed8e5a5351b42e2850207237a2bf66 and bundle
`43e504526614e7ed31c8f65589bb9ed6669e7d857eb2d2a235962579defc768d`.
The first build measured smoke alone. Superseded it before submission
by separating the native group. [ARM64 CI](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52364214999)
matched both builds, accepted smoke (0.3 s, 22.4 MiB) and rep/0
(7.7 s, 44 MiB) and classified all six verifier fixtures correctly.
Verified the measurement archive, pins, remote tree and PR head.
No Pi result follows from these hosted checks. Follow #95 through review,
queue and report. No duplicate request.

## Review follow-up

[Review](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/95#issuecomment-8161220059)
found an unhandled task alarm and five oversized serial
timeout budgets. Supersede the initial pins above with
[18d28ef36d3f93a9c20af316b9c6d1586dfb3791](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/18d28ef36d3f93a9c20af316b9c6d1586dfb3791/workloads/marscom-modem/sindri-300s-interval-arm64).
Source 2b8804ddc2c505c8fa7fe1c6093af3017613ed72,
bundle `e32b911fbb02171bb2dc7d8665269f1cabc8e9db4a8c10022b4025d2eaf70ded`.
The five serial calls now have 60 s each, within a 420 s alarm.
SIGALRM raises TimeoutError for subprocess cleanup. With slow tx
and separately slow rx the child PID was gone after the exception
and neither attempt wrote a result. See the pinned README for reproduction.
The scoring pins, candidate, task IDs, seeds and native hashes are unchanged.

[Revised CI](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52365359786)
passed both builds, comparison, smoke (0.3 s, 22.6 MiB), rep/0 (7.8 s,
44.1 MiB) and all six verifier cases. The remote tree and pins match.
[Review limit](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/95#issuecomment-8161336444)
holds this revision until December 29 at 09:01 UTC. Review resumes
automatically. No queue ID or Pi result yet. Follow the same PR.

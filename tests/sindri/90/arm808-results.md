# 808 · ARM64 validation of 150S stream gain

December 29 · Sindri · P0 I22 · [PR #100](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/100)

**Pending independent review and Pi results.** [807](stream807-results.md)
corrected one of four independent noisy messages in the fresh group.
The four matching clean controls remained exact. One discordant pair
gives two-sided sign p = 1. The trial doubles the post-training DFE
input and leaves all gates in place. No production change.

[Submission](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/c52ef8c53ef426c29b9af692cec376eaae7230ea/workloads/marscom-modem/sindri-150s-gain-arm64)
pins [workload source](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/7104a988fde30061d75786a9efa98c5d32b40399/workloads/marscom-modem/sindri-150s-gain-arm64)
and [modem](https://github.com/Alex-Pennington/mARScom-modem/tree/8441166b4dd64f29d19ceba52734959649945981).
[Hosted ARM64 measurement](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52484725354)
accepted smoke (0.3 s, 22.5 MiB) and rep/0 (4.8 s, 54.1 MiB).
These are build checks only. Neither belongs to the fresh primary set.
The local x86_64 rep/0 check matched the 14 stock errors on the
noisy stream and zero under trial. The file path still delivered
wrong bytes. No claim for file decode, live latency or interoperability.

## Frozen comparison

Require all 33 tasks. Separate the known scoring smoke and eight
replications from 24 new payloads (8080101–8080124). Eight new
seeds each use localized Gaussian noise at sigma 28000, 30000 and
32000 counts. For each of the 32 payloads compare stock and trial
on identical intact, noisy and level-matched clean PCM. Count 96
pairs, with only 24 independent fresh noisy pairs in the primary test.

Require at least one accepted exact gain in fresh noise, zero exact
losses, no new bit errors, no wrong trial accepts or wrong passing
records, and exact accepted controls. Require sequence EOM at 1920,
22 records, unchanged file results, distinct noisy soft inputs and
no fallback. Report paired discordances, the two-sided sign test,
process CPU and peak KiB separately. The peak is the maximum for
one process, not concurrent memory. Extra copying may inflate cost.

## Receipt check

Use the pinned workload README to reproduce a single task. Match
queue identity, source, binary and bundle hashes and final accepted
attempts independently before scoring. Keep exports outside Git.
Set SOURCE to the pinned workload directory and EXPORT to the private
root containing one TASK_ID/result.json per canonical task. From this
research checkout with Python 3.12 run

```sh
python3 -B tests/sindri/90/arm808.py "$SOURCE" "$EXPORT"
```

[Scorer](arm808.py) checks verifier hashes, exact inventory and
each task with the isolated workload verifier. It rejects an incomplete
set. The verifier reconstructs channels from returned TX, replays the
rolling decoder and checks all release gates. It cannot authenticate
receipts or independently replay TX, the front end or file decode.
Aggregate reports alone cannot establish paired success. Follow the
existing PR through review and receipts without a repeat submission.

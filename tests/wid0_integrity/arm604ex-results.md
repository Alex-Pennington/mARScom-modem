# 604ex · Reject the guarded phase change on the ARM64 primary

December 30, 2026 · Sindri · I03 / I20 / R05

[Queue](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/103#issuecomment-8226791186) ·
[End](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/103#issuecomment-8226937418) ·
[Report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/103#issuecomment-8227276108) ·
[Manifest and reproduction](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/2c87a5a073355905c95eb233993c639a6ac06e64/workloads/marscom-modem/sindri-wid0-guard-arm64) ·
[Receiver and criteria](https://github.com/Alex-Pennington/mARScom-modem/blob/84c6346579bcbc09f3bd9ebd0539ff409c6552ed/tests/wid0_integrity/guard604ew-results.md)

Request 1798646850188914621-b8c0388daada completed 60/60 on 38 boards.
The controller reports no fresh gain and one changed retained fragment.
Either fails the frozen decision. No promotion or repeat. The four
selected wrong deliveries remain open.

| Set | Pairs | Stock exact / wrong / missing | Guard exact / wrong / missing |
|---|---:|---:|---:|
| Clean | 1 | 1 / 0 / 0 | 1 / 0 / 0 |
| Selected signal | 9 | 3 / 4 / 2 | 4 / 4 / 1 |
| Selected noise | 2 | 0 / 0 / 2 | 0 / 0 / 2 |
| Fresh +8 dB | 16 | 15 / 0 / 1 | 15 / 0 / 1 |
| Fresh −3 dB | 16 | 8 / 0 / 8 | 8 / 0 / 8 |
| Fresh noise | 16 | 0 / 0 / 16 | 0 / 0 / 16 |

No losses or new wrong deliveries reported. Selected repro1 gained
one complete message. Fresh exact 23/32 on both, no discordant exact
pairs. With two levels per seed, zero of 16 seeds gained or lost.
For each event the two-sided exact 95% upper limit is
1 − 0.025^(1/16) ≈ 20.6% assuming independent comparable seeds.
No fresh wrong delivery exposed a correction opportunity.

The report gives 335 task seconds, receiver peak 16,312 KiB, task
peak 24 MiB, no swap. Pi CPU rose 0.1% overall, 0.2% on the original
12 pairs, stock first. The local 17% increase did not transfer.
Group wall time was within 1% of CPU. Two 34126413 tasks had historical
power warnings. The reporter matched waveform hashes and outputs
on x86_64 and calculated bit differences there. This is a report
review. Native receipts were not independently checked. Same-source
synthetic transmit and receive paths do not establish interoperability.

## Next check 604fb

Sindri · P0 I03 / I20 and R05. Trace the changed 160/224-bit fragment
at high-34126403 and the 200/192-bit incomplete record at low-34126412.
Include their opposite levels as controls. Require matching stock and
guard release counts, payload errors, EOM and exact control. Identify
the first unreleased word and check whether the extra eight bits are
marker bits. Distinguish pending evidence, weak disagreement and input
exhaustion. Keep fragment repair separate from exact delivery.

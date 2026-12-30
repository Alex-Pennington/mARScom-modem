# 604hu · ARM64 validation of joint scoring

December 30, 2026 · Sindri · P0 I01 / R03

[Submission #104](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104) ·
[Manifest and criteria](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/bb5c144ff7df947e1dc10780c2940e63487b9a21/workloads/marscom-modem/sindri-wid0-joint-arm64) ·
[Local baseline and screen](https://github.com/Alex-Pennington/mARScom-modem/blob/bce9ad115b232ca8b42e412805cc0cdc069da42f/tests/wid0_integrity/screen604ht-results.md) ·
[Build measurement](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52845697378)

One submission, no repeat. The two hosted ARM64 builds of
7149a25fcaad4b6b7cee9c623519e43cfccea72d matched. All five
measurement tasks were accepted, peak 28.8 MiB and maximum 8 s.
Good smoke accepted, three negative verifier cases rejected.
The pinned submission checks passed at
bb5c144ff7df947e1dc10780c2940e63487b9a21. Hosted measurements
qualify the bundle. They do not establish a Pi result.

Check 159 distinct final receipts. Keep the 15 reproductions
(including smoke) apart from 48 new weak pairs and their matched
+8 dB and noise controls. The low stratum has 24 at each of
−5 and −3 dB. Require all three local gains to reproduce,
independent net exact improvement and no adverse pairs under
the manifest. Keep changed wrong bytes with equal distance under
review. Separate paired counts from per-seed inference. Reserve
raw verification for authenticated native results.

## Implementation limits

Inspection confirms that the nonzero recovery branch, weak stop
and pending exclusions stay intact. Any failed column clears the
joint decision permanently. The 1e-8 margin is a numerical tie
cutoff. The sole item in a singleton list can replace stock without
competition. Four of 15 local scoring events were singletons, none
replaced stock. A replacement precedes EOM search. A preserved
endpoint is an observation on tested pairs, never a guarantee.

The workload records shared counts, replacements and both minimum
gain and phase leads after the decision. Singletons have null gaps.
With the added logging the clean waveform matched byte for byte.
On 39126404 the 71 proposals again repaired ten bits at word 2
with phase lead 0.03615782704 and gain lead 1039.89663. This is
a build parity check on an existing case. It adds no gain to the
preliminary tally.

## Next check 604hv

Sindri · P0 I01 / I03 / I20 / R03. Test the frozen joint arm on
the [four previous wrongs](arm604ab-results.md#open-evidence)
and the earlier fragment failures at low 29126423 and
[high 34126403](stop604fb-results.md), with their opposite-level
controls. These eight paired diagnostics are outside #104.
Check whether a singleton or a split explains a retained wrong,
a new error or a changed fragment. Require historical stock
parity, all exact controls preserved, no endpoint or fragment
change, new wrong or increase in error count. Distinguish an
improved wrong from a recovered message. Do not tune on these
rows or count them as independent primary evidence.

## Disposition

December 30. [Approved](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104#issuecomment-8235685025)
at the pinned head, merged a884041, [registered](https://github.com/Alex-Pennington/greybeard-pi-cluster/commit/44f26f6768f1f6b45ef27a066dbc2500e4325cca)
and [queued](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104#issuecomment-8235704239)
as 1798667339398302224-136bfe8d6edd. [604hv](history604hv-results.md)
separately rejects promotion on a historical fragment. Preserve
the Pi primary and assess it against its own criteria. No repeat.

[Controller end](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104#issuecomment-8235821294)
and [receipt](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104#issuecomment-8235833003)
match the workload, head and request. 159/159 tasks were reported
accepted at exit 0, no failures, 0.3 aggregate compute hours,
21:49:30 to 21:52:56 UTC.

## Detailed report and decision

December 30 · Sindri · P0 I01 / I02 / I03 / I20 / R03 / R05.
**Reject 604ht.** [Report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104#issuecomment-8236177549)
matched the request and reviewed revision. No independent gain.
One incomplete fragment changed. No repeat. No corresponding
modem issue found. The 120 s stream cut and ITU Poor conformance
panels have different baselines.

| Set | Pairs | Stock exact / wrong / missing | Trial exact / wrong / missing |
|---|---:|---:|---:|
| Smoke | 1 | 1 / 0 / 0 | 1 / 0 / 0 |
| Selected | 6 | 2 / 4 / 0 | 4 / 2 / 0 |
| Other reproduction signals | 6 | 2 / 1 / 3 | 3 / 0 / 3 |
| Reproduction noise | 2 | 0 / 0 / 2 | 0 / 0 / 2 |
| Fresh −5 dB | 24 | 7 / 1 / 16 | 7 / 1 / 16 |
| Fresh −3 dB | 24 | 9 / 3 / 12 | 9 / 3 / 12 |
| Matched +8 dB | 48 | 47 / 0 / 1 | 47 / 0 / 1 |
| Matched noise | 48 | 0 / 0 / 48 | 0 / 0 / 48 |

All three reproduction gains matched. Fresh weak exact delivery
was 16/48 (33.3%) on each. The report explicitly gives zero
gains, losses or new wrongs. No discordant exact pairs, two-sided
exact p = 1. For each zero event the two-sided exact 95% upper
bound is 1 − 0.025^(1/48) = 7.40% assuming independent seeds.
Do not pool controls, which reuse the weak seeds. All 50 noise
inputs remained empty. No changed acquisition, WID, block count
or endpoint reported. No fresh weak replacement in 13 decisions.
The sole fresh replacement was a singleton on high-40126413
that removed 22 errors from an incomplete return. The no-change
rule applies even to a cleaner fragment.

The reported mean weak CPU increased from about 2.95 to 5.20 s
per pair member (1.77×), wall 2.97 to 5.25 s. Peak shared process
17,280 KiB and whole task 26.2 MiB, no swap. Stock ran first.
Total 1,131 task seconds on 78 boards. Two past power warnings
on low-40126442 and low-40126443. The reporter's x86 replay
matched all wave hashes, output digests, states and votes and
supplied the bit locations. The manifest, source pins, strata,
denominators and arithmetic were checked independently. Native
per-ID receipts were unavailable. No field or live claim.

## Next check 604hy

Sindri · P0 I01 / R03 first. Trace the six wrong words in
low-40126407/0, 12/8, 33/2,5,6 and 48/2. Distinguish absent
truth before refinement, nonzero recovery, weak or pending
exclusions, no first-pass disagreement and split votes.
Check reported per-word errors, actual delay and vote counts
with same-seed +8 dB controls. Require unchanged paired outputs
versus the uninstrumented workload, exact controls and no
reference in selection. If truth is absent, reject ranking alone.

I02 / I03 / I20 next. Separate payload errors from marker errors
and unreleased bits at low-40126417/9, 37/4 and 45/2. Include
high-40126413/2 as a singleton control. Require an actual complete
marker in released evidence before attributing a miss to bit
damage alone. Keep R05 open for 12 unidentified and two further
empty weak inputs pending per-ID evidence. Of 14 weak fragments,
11 reportedly already have correct payload prefixes.

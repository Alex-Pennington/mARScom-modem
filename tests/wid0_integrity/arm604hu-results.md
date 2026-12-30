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
21:49:30 to 21:52:56 UTC. The [detailed comparison](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104#issuecomment-8235833306)
is pending. No per-ID verification or paired inference from this
timer. No modem issue matches the joint study. The 120 s stream
cut and ITU Poor conformance panels have different baselines.

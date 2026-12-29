# I22 · ARM64 interval replay on 300S

December 29 · Sindri · [Report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/95#issuecomment-8174945847) · [Frozen workload](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/18d28ef36d3f93a9c20af316b9c6d1586dfb3791/workloads/marscom-modem/sindri-300s-interval-arm64) · [Private verification instructions](arm695-results.md)

**Controller reports a pass for offline replay.** The receiver delivered
stock bytes. No integrated gain, independent receipt verification or
live timing claim. Hold publication as a breakthrough. The original
request 1798507283050726002-53afb3b8c50c ended 37/37 exit zero,
0.3 compute hours, longest 31 s, peak 42.3 MiB. Matched the end
notice, head, 8441166 baseline, core and verifier hashes in
[695](arm695.py). Smoke, four [694](windows694-results.md) comparisons
(six gains) and sizing fresh/15 (one gain) are excluded below.

| Held-out signal | Stock accepted exact | Stock accepted wrong | Unchanged rejects | Shadow accepted exact | Stock bit errors |
|---|---:|---:|---:|---:|---:|
| Step | 3 | 20 | 8 | 23 | 914 |
| Ramp | 7 | 17 | 7 | 24 | 817 |
| Intact and dip | 62 | 0 | 0 | 62 | 0 |
| Total | 72 | 37 | 15 | 109 | 1731 |

Recomputed from the public table. Accepted exact moves from 72/124
(58.1%) to 109/124 (87.9%), +29.8 points, holding acceptance fixed.
Zero reported new wrong deliveries or exact losses. Rejects remain
rejected even though the shadow recovered their bytes. The file path
is unchanged, with 15 exact, 32 wrong and 15 rejected on 62 step/ramp
signals. The delay rows independently sum to 10 exact, 37 wrong
and 15 rejected in stock streaming. All six at 200 ms were rejected.

The reported union of 23 improved seeds implies 14 both, six step
only, three ramp only, eight neither. Recompute two-sided 95% exact
binomial intervals with scipy.stats.binomtest(k,31).proportion_ci()
for k=23 (55.4–88.1%) and k=0 (0–11.2%). Conditions share a seed
and noise. These are descriptive intervals for this grid. The signed
seed result under a symmetric null is 2/2^23. No independent
payload joins are available to check the reported union.

Across 144 signals the controller reports 95 candidate intervals,
61 changing decisions, zero prior changes or new errors, all markers
at 1920 and wrong passing blocks 58 to zero. Offline CPU 4.7–5.1 s
per signal versus at most 1.1 s stream and 1.4 s file. The controller
replayed returned observations without regenerating native reception.
Per-seed failures, soft values and receipts remain unavailable here.
Keep I22 open. Test positions beyond 36% + 0–200 ms before considering
integration. No new cluster request. No existing modem issue specific
to the 300S interval replay was found.

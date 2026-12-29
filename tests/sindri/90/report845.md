# I22-O · ARM64 accepted overruns fail the 300S terminal study

December 29 · Sindri · [Detailed report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/99#issuecomment-8182129373) · [End receipt](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/99#issuecomment-8181875783) · [Frozen criteria](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/95a312500f998a3707038d117b9d1fb63d790f57/workloads/marscom-modem/sindri-300s-terminal-arm64/README.md)

**Fail.** The controller reports six accepted 270-byte streams without
a marker for 239-byte messages, all steps at +3780 ms. Stock delivered
these bytes. The trial never acted on these cases. Neither replay gets
credit for an overrun. Do not promote, resubmit or change defaults.

Matched request 1798538128739536684-57a7b071a7a6, workload
sindri-300s-terminal-arm64 and 95a3125 to the [submission](arm797-results.md).
Reported 29/29 exit zero, one smoke, four replications matching
[796](terminal796-results.md) with four gains, 24 fresh payloads below.
No independent native export check. The controller replayed returned
soft evidence. Local source and aggregate arithmetic checks only.

| Fresh signals | Stock and original eligible exact | Trial eligible exact | Accepted overrun | Rejected |
|---|---:|---:|---:|---:|
| Step 24 | 0 | 7 | 6 | 11 |
| Ramp 24 | 0 | 13 | 0 | 11 |
| Intact and dip 48 | 48 | 48 | 0 | 0 |
| Total 96 | 48 | 68 | 6 | 22 |

20 paired shadow gains, zero exact losses, new wrong deliveries,
new bit errors, earlier release edits or marker shifts versus original.
Wrong passing records 34 / 25 / 0 and payload errors 1911 / 1097 / 0
for stock / original / trial. Zero prefix errors cannot make a missing
end valid. Gains span 15/24 independent seeds (reported 95% interval
41–81%), losses 0/24 (0–14%). The signals within seeds are paired.
File on the 48 disturbances was 3 exact, 23 accepted wrong and 22
rejected with 1420 errors. No live claim.

Stock missed EOM on 15 disturbances. Nine stayed rejected. Accepted
IDs were fresh/0, 1, 6, 7, 12 and 18. File also accepted 270 bytes on
0, 1, 7 and 18. The IDs map to four sigma 900 and two sigma 9000.
Six of eight steps at this shift failed this way. Targeted boundaries
do not estimate field prevalence. Reported cost 0.2 compute hours,
32 s longest, 42.1 MiB peak. Per signal at most 1.54 s stream CPU,
1.4 s file and 4.7–5.1 s analysis. Historical power warning on
fresh/12, none active.

## Decision and open evidence

P0 I22-O, Sindri. Reproduce fresh/0 versus fresh/13 (same shift,
opposite sigma, outside accepted list) including intact, ramp and dip.
Compare native marker, lengths and all-pass path. Require independent
byte and gate checks. Before qualifying any remedy require zero
accepted overruns, false endings, wrong passes, new errors or exact
losses. Use the [export scorer](arm797-results.md#evidence-check)
only with all authenticated receipts. No matching modem issue found
for this workload, 300S terminal or I22. The Appendix C busy interval
in #85 concerns a different receiver. Result cross-post pending a
corresponding issue. No breakthrough.

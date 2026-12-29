# 770 · ARM64 validation of the global one-bit comparison

December 28 · Sindri · P0 I23-T · [Scope and frozen study](https://github.com/Alex-Pennington/mARScom-modem/blob/c9dc17302147ea84a2358e8082bbc41a298c5415/tests/sindri/90/global769-results.md)

**Preliminary.** [Cluster PR #98](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/98)
opened at [c7fe3ee](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/c7fe3eeee49bb670361ad2b5b415bceb321a3d33/workloads/marscom-modem/sindri-i23-global-arm64).
Independent review, registration, queue ID and receipts are separate
milestones. No fleet outcome yet. Follow this request only.

## Reproducibility

[ARM64 build and measurement](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52442674721)
on source 2e95cef16644ab3ddb3f33cd59a05a82a38d785f compared two
builds and attested the bundle. SHA-256 is
`f0dfa21a05ec6bd5db5e438180dc06063ac040af922eda370f201d7d58012142`.
Smoke and bridge/0 were accepted on the CI runner (3.0 and 2.9 s,
27.2 and 26.7 MiB). One valid and four altered verifier fixtures
received their expected verdicts. The [pin check](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52443026270)
passed. None of these checks count toward fresh validation.

Follow the [workload instructions](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/c7fe3eeee49bb670361ad2b5b415bceb321a3d33/workloads/marscom-modem/sindri-i23-global-arm64/README.md).
The QR implementation matched the local reference on 12/12
x86_64 observations (bridge/0, /3 and /5). Maximum absolute difference
in squared-error contrasts was below 0.001. On 7690101, bit 1760 was
wrong in all four conditions. The advance and echo alternatives at
707 left that error untouched. This is the same open mechanism as
[768](rank768-results.md), now with the blocks reversed.

## Receipt checks

First authenticate platform, queue ID, build and attempt provenance.
Reconcile retries once per ID, requiring exit zero. Keep the canonical
task folders and results outside Git. With Python 3.12, set JOB to
the pinned workload folder and EXPORT to the directory containing
smoke/result.json, bridge/0/result.json through bridge/8/result.json
and fresh/0/result.json through fresh/23/result.json.

```sh
python3 -B tests/sindri/90/arm770.py "$JOB" "$EXPORT"
```

The [scorer](arm770.py) pins and isolates the verifier, checks all
34 IDs and short controls, rejects repeated scored signals, verifies
the bridge error sets and separates 36 bridge from 96 fresh pairs.
It detected an injected loss and refused partial coverage locally.
Require at least one fresh exact gain, zero new wrong bits, zero
exact losses, no nonclean deliveries and no bridge discrepancies.
Report residual clean wrongs even if the paired screen passes. Use
the two-sided exact sign test on fresh per-seed net gains, excluding
ties. Compare CPU and memory separately using controller receipts.

Witness checks cannot independently certify waveforms. Compare input
and source hashes before attributing platform differences. Native
application verdicts, live cost, protected recoveries and interoperability
remain outside this test. Retain all existing protections.

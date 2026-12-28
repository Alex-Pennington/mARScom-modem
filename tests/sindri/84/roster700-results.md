# 700 · ARM64 Pi segmented ring comparison

December 28 · Sindri · [Detailed report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/94#issuecomment-8162045488) · [Result on #84](https://github.com/Alex-Pennington/mARScom-modem/issues/84#issuecomment-8162163494) · [Memory on #92](https://github.com/Alex-Pennington/mARScom-modem/issues/92#issuecomment-8162168514)

Request `1798477692502301797-c925a4172938`, job 17c02cf, bundle
`da67097ba80835961f99d2e3ba0088c2334e1273fe47fd60109051d351bf47d9`.
Stock 8441166 vs ring enabled 10108a1. The public v3 summary matches
the reported digest and covers all 99 modes at 60 pairs each. Both
arms exact with EOM throughout, zero differences, gains, losses,
wrong, missing or extra bits, failed arms or missing segments.
The manifest matches all IDs, seeds and receiver binary digests.
5,940 distinct result hashes are indexed. The underlying receipts
and metrics were unavailable for independent reconstruction.

| Family | Pairs | Binaries | Payload bits per arm | CPU seconds stock / ring |
|---|---:|---|---:|---:|
| Serial | 780 | Different | 51,299,520 | 30,025.8 / 29,885.3 |
| Appendix C | 1,860 | Same | 737,280,000 | 57,313.7 / 57,316.5 |
| Appendix D | 3,300 | Same | 954,809,280 | 82,521.5 / 82,518.3 |

Only serial exercises a binary difference. Zero discordant pairs on
related synthetic segments give no directional evidence. Boards were
shared. No speed, prevalence, continuous conformance or merge claim.

**R30.** The separate [v2 summary](https://github.com/Alex-Pennington/mARScom-harness/blob/e6ee9bccc06fee7f148741c29c4e5524c2c79953/proofs/ledger/ring84-hour99-v2-summary.json)
also matches its report, 5,936 exact pairs, 97 complete modes. All
four v2 gaps passed in v3, without carryover. In order 75L/11, /27,
/30 and 75S/43 the controller reported tree peaks of 333,288, 333,392,
333,400 and 343,112 KiB. Only these exceeded 320 MiB. At 448 MiB
the minimum margin was 112.9 MiB. No stage or arm attribution.
Seven pre-launch power refusals on one board were retried successfully,
5,947 attempts overall and 107.9 accepted task hours. Preserve the
four controls for the next candidate. The later modem #93 change
was outside both runs.

**R31.** A nominal minute at 75 bps has 4,500 bits. The generator
uses 562 whole bytes, so 75S, 75L, D0S, D0M and D0L each have 269,760
bits in 60 segments, 3,596.8 seconds of payload. Verified every
generated bit across those joins against an independent O.153
recurrence. The other 94 modes have full nominal counts. Total
1,743,388,800 bits per arm, 1,200 below nominal before decoding.
Interpret the summary's seconds as nominal. For a future full-hour
requirement, test alternating 562 and 563 bytes with cumulative
offsets, requiring 33,750 bytes and uninterrupted pattern phase per
75 bps mode. Do not repeat this job.

## Public audit

Use this branch with Git, curl and Python 3.12. Create scratch
outside the checkout by running the following from the modem root.

```sh
set -eu
d=$(mktemp -d)
git init -q "$d/pi"
git -C "$d/pi" fetch --depth=1 https://github.com/Alex-Pennington/greybeard-pi-cluster.git 17c02cf234bd18f71e2145a0efa07040570bb511
git -C "$d/pi" checkout -q --detach FETCH_HEAD
for v in 2 3; do
  curl -fsSL "https://raw.githubusercontent.com/Alex-Pennington/mARScom-harness/e6ee9bccc06fee7f148741c29c4e5524c2c79953/proofs/ledger/ring84-hour99-v$v-summary.json" -o "$d/v$v.json"
done
python3 -IB tests/sindri/84/roster700.py "$d/pi/workloads/marscom-modem/p1-ring84-hour99-arm64-v3" "$d/v3.json" "$d/v2.json"
```

[Audit](roster700.py) checks pinned inputs, rejects any digest or
verdict mismatch and prints the family totals and v3 gap references.
If verified exports become available, independently regenerate each
summary with its own job's summarize.py and reconcile per-ID hashes,
retries, stage metrics if present and health exclusions.

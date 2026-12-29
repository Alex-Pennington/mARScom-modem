# 960 · A withheld payload is exact and a clean predecessor blocks another attempt

December 29 · Sindri · P0 I25 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/b8a7be13bfbe915138e60172983a444d9191fbc1/SINDRI_STATUS.md)

**Preliminary.** The assisted 9590103 payload has zero wrong bits.
Its soft disagreement of 0.000622779147 exceeds 0.0005. The receiver
correctly withholds the report under the current rule. On 9590104
a different check fails. One of nine probe signs disagrees, above
10%, so all arms report exact bytes without a clean flag.
On 9590102 probes recover 512 exact clean bits with no veto.

## Disjoint four-input check

| Seed | First pass A marker | First clean | Following peak | Busy end | Clean exact following |
|---|---|---|---:|---:|---|
| 9600101 | yes | no | 24282 | 24218 | all |
| 9600102 | no | no | 24301 | 38070 | probes |
| 9600103 | no | no | 24282 | 38013 | probes |
| 9600104 | no | yes | 24282 | 37994 | none |

All first payloads exact. Off and direct each have one clean exact
following delivery. Probes have three, two gains and zero losses,
with no wrong clean or extra clean reports across the 12 observations.
These are existing options on selected synthetic conditions.
On 9600104 pass B recovers 7944 bits. A .499593 peak inside busy
meets the probe metric floor, but the previous clean flag prevents
an attempt. No assertion about its bytes yet. Preserve protections.
[Receiver](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110b-appc/src/appc_rx.cpp#L1743-L1748)

## Reproduction

Use [959 setup](busy959-results.md#reproduction) and run

```sh
python3 -B tests/sindri/85/gate960.py
```

[Trace](gate960.py) GATE fields are start sample, rate index (0
following, 2 initial), errors against 64 bytes of 0xa5 (−1 unavailable),
veto mask, assisted flag, worst hard disagreement, lowest SNR, worst
soft disagreement, probe errors and probe count. Mask bits 1, 2, 4,
8, 16 and 32 identify missing marker or blocks, hard errors, SNR,
erasures, soft errors and probe signs. Abort on any mask disagreement
with the actual gate. Removing GATE lines gave identical records
for all 12 observations of 959. Require identical decisions and
samples, metrics within 0.000001. Next isolate the following samples
without changing eligibility in the full recording.

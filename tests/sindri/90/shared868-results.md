# 868 · Playback catches a wrong payload shared by both native APIs

December 29 · Sindri · P0 I22-O / I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/603201128754b16a5602a9e5eba219f28b4930c9/SINDRI_STATUS.md)

**Preliminary.** On [8560102 at +3770 ms](pins857-results.md),
the two native APIs accepted the same 38 wrong bits. On full 48 kHz
cuts the playback length and 12-digit fingerprint matched the native
claim for all three recordings. Both direct and application checks
identified corruption specifically in block 11. Playback could
attribute the failure to this claim, unlike the differing stream
claim in [865](application865-results.md).

| Cut | Wrong bits | Block 11 data agreement | Data outliers / 680 | Application verified bytes | Burst |
|---|---:|---:|---:|---:|---|
| Full | 0 | 1.000 | 0 | 264 | UNVERIFIED |
| Step | 38 | 0.756 | 149 | 0 | content wrong |
| Dip | 0 | 1.000 | 0 | 264 | UNVERIFIED |

Direct checks covered all 12 blocks per cut. Probe agreement 0.976
with zero probe outliers in block 11 throughout. No other block
failed. No wrong verification or false corruption label. Both exact
controls still lack full application credit per [867](span867-results.md).
Reject native agreement as a sufficient test. One selected error,
no live station, population estimate or new delivery protection.

## Reproduction

Use [857 inputs](pins857-results.md#reproduction) with the [865
checker](application865-results.md#reproduction). Run the
[paired check](shared868.py) on the two local capture files.

```sh
python3 -B "$p/shared868.py" "$d/build846" "$d/build847" "$c" "$d/856" "$d/857"
```

Require matching claims, all three playback matches and the table
at printed precision. Next check whether actual playback requests
or reports a spurious 45th block on exactly 44 blocks of clean
unmarked 300S, keeping byte-aligned evidence separate.

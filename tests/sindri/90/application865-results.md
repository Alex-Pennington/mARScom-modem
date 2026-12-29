# 865 · Playback identifies corruption but the stream claim remains unverified

December 29 · Sindri · P0 I22-O / I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/b382b63f4314f258a10257d2601049b3cec27329/SINDRI_STATUS.md)

**Preliminary.** The application did not reproduce the [direct
verdict](judge864-results.md) on the stream claim. On the same
8570102 step audio, its own playback matched the file claim. These
two claims differ by one bit, with 66 wrong bits in common.
Neither received a verified success.

| 48 kHz full cut | Playback fingerprint matches | Content verdict | Verified bytes | Burst result |
|---|---|---|---:|---|
| Clean, both claims | yes | whole blocks only | 264 | UNVERIFIED |
| Step, stream | no | not checked, other bytes | unreported | UNVERIFIED |
| Step, file | yes | wrong, block 11 | 0 | content wrong |
| Dip, both claims | yes | whole blocks only | 264 | UNVERIFIED |

One playback per recording, reused for both claims. Matching uses
the reported 12 hex digits and length, not a full byte comparison.
The two intact controls were exact. The application counts 12 checked
blocks of 13 and credits only 264 of 270 bytes. I22-Q remains open.
At 300 bits/s each 0.6 s block spans 180 bits, but block_bytes
truncates to 22 bytes before multiplying. This is a coverage discrepancy,
not evidence that a wrong payload was verified. The playback checker
also floors bytes per block when sizing its analysis.

## Reproduction

Use the [864 setup](judge864-results.md#reproduction), including
tools/content_check.py from 8441166. Run the [driver](application865.py).

```sh
python3 -B "$p/application865.py" "$d/build846" "$d/build847" "$c" "$d/857"
```

Require the table above. The driver reuses the 864 renderer and
replaces only its reporting callback. The step truth print is a
renderer label and causes no additional playback. Unset strict option,
unknown start, zero offset, full original 48 kHz integer samples.
No station or live service. Next use the station's 8 kHz conversion
on the identical interval and examine coverage separately from byte
matching. No change to verification or release policy.

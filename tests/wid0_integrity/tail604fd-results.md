# 604fd · The next two words still prevent completion

December 30 · Sindri · P0 I03 / R05 · preliminary

[Plan](stop604fb-results.md#next-check-604fd) · [Probe](tail604fd.py)
· [Tests](test_exchange604fc.py) · [ARM64 decision](arm604ex-results.md)

**Reject first-pass restoration alone on high-34126403.** Even with
the correct first pass on the withheld word 4, using first passes
for the rest gives 11 payload and 14 marker errors. No choice
between first pass and refinement on word 5 gives an exact payload.
Keep the weak stop. No promotion or repeat of #103.

| Zero-based word | Quality | Payload errors first → refined | Marker errors first → refined | Fill errors first → refined |
|---|---:|---:|---:|---:|
| 4, withheld | 0.209692 | 0 → 20 | — | — |
| 5, observed only | 0.176900 | 11 → 9 | 7 → 10 | — |
| 6, observed only | 0.168933 | — | 7 → 8 | 11 → 12 |

The released word 3 was corrected only by the guard. The figures
above match across both arms. For 34126412 at −3 dB the last
word still had 13 → 18 marker errors. At +8 dB that word was
exact including fill. The probe stops all output handling at the
first weak disagreement, then records at most two more available
words. It never appends them or scans them for an end marker.
Truth and length are used only for offline scoring.

All three paired outputs and waveform bytes matched the plain
build. This local observation concerns two selected seeds. It
does not measure how often weak stops protect other messages.
The damage mechanism in the weak tail remains open.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
Require exact counts and quality within 0.000001.

~~~sh
cd tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B tail604fd.py
python3 -B -m unittest test_exchange604fc
~~~

## Next diagnostic

Sindri, R05. Distinguish channel attenuation from tracking error
on 34126403 by measuring the filtered clean component, noise and
actual timing across words 3–6, with 34126412 at both levels.
Check if low quality persists despite strong clean input. Require
unchanged output and retain all original stops.

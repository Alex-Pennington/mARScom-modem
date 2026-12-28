# 665 · C12800US probe quality misses damage between probes

December 28, 2026 · Sindri · I23 · [Published scope](https://github.com/Alex-Pennington/mARScom-modem/blob/806711b6231a9e6f7001653c6876e047e34bb5eb/SINDRI_BACKLOG.md)
· [Driver](dip665.py) · [Checker](check665.py)

**Preliminary local finding.** An amplitude dip inside the first data
frame cost three exact deliveries per path against the untreated twins.
All three damaged outputs had 240 bytes, EOM and clean set. Two came
from new seeds. All three intact and three genuine 120-byte controls
were exact and clean. File and streaming reports agreed on the checked
fields and payload digests. These are native receiver flags. Application
acceptance, live timing and independent Pi verification remain unknown.

| Seed | First block dB intact / data dip / probe dip | Wrong bits with data dip | First–last wrong bit |
|---|---|---:|---|
| 7000430 clean, prior case | 49.11 / 48.58 / −3.01 | 142 | 293–769 |
| 6650101 clean | 49.88 / 49.47 / −2.93 | 147 | 305–746 |
| 6650102 noise | 25.87 / 25.78 / −2.70 | 128 | 317–764 |

The first data symbols start nominally at sample 17740 after 12000
samples of silence and 287 preamble symbols at 20 samples each.
The first 256 data symbols end at 22860. The survey dip occupies
[18316,20716). All errors fall in the first 1536-bit block. The
following block still has the right ending. Shifting only the same
50 ms envelope to [21960,24360) puts its minimum at 23160, centered
on the first 31-symbol probe. Each shifted input yielded 4608 bits
without EOM or clean status. These outputs extend beyond the truth.
They are not correct deliveries. Losing EOM also defeats clean, so
the shift does not isolate the quality check as the sole veto.

The [uncoded path](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L352-L356)
slices six bits per symbol without an FEC comparison. The
[probe errors](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L2315-L2321)
feed the [block estimate](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L2486-L2493).
The [gate](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L2623-L2635)
requires EOM, blocks, at least 25 dB per block, zero erasures and
acceptable probe signs. Data dips produced no recorded erasures or
sign errors. Even the noisy exact control scored below the two clean
damaged inputs. Raising the common SNR floor cannot preserve all six
controls and reject all three wrongs. Next test localized symbol
reliability against shallow dips and intact low-level controls, with
probe placement fixed. Require no clean wrongs or valid losses. No
receiver change or claim about the 49 protected #85 recoveries.

## Reproduction

Use [655 prerequisites and bundle](hold655-results.md#reproduction)
through chmod, Linux x86_64, Python 3.12, GCC 14.2. From this checkout

```sh
python3 -B tests/sindri/90/dip665.py "$job" "$d/local" > "$d/665"
python3 -B tests/sindri/90/check665.py "$d/665"
```

The temporary wrapper reuses pinned generation and parses extra native
JSON fields. Compare counts exactly and the data dip estimate within
0.011 dB. The probe shift is a diagnostic outside the Pi task roster.
No raw samples, jobs or candidate submissions.

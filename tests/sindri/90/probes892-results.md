# 892 · The first probe accounts for 86% of excess error

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ae9f6226da34e9711686e6eeebb92e06eef2291d/SINDRI_STATUS.md)

**The quality drop is concentrated at entry.** The first scored
frame accounts for most of the increase on both intact inputs.
Both stock and trial delivered both 240-byte payloads exactly,
with all 22 records passing, EOM at 1920, no fallback and unchanged
1.5/0.5 dB gates. This is a local measurement on one known and one
fresh synthetic payload. Keep the [full-level veto](half835-results.md).
The preceding 891 commit subject used I22-T in error. Both studies
belong to I22-L.

| Seed | Burst stock → trial dB | Error sum stock → trial | First frame share | First two share |
|---|---|---|---:|---:|
| 8030101 | 36.131 → 19.855 | 0.165714 → 7.029482 | 85.975% | 99.986% |
| 8920101 | 36.164 → 20.256 | 0.164451 → 6.409587 | 85.945% | 100.345% |

Divide cumulative trial minus stock squared error by the net
increase over the full span. Later improvements can put that
ratio above 100%. The first 1440 symbols contain 36 frames of
40 symbols, with the [last two excluded](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/equalizer/frame_dfe.h#L20-L22).
The 34 probes contribute reference energy 679.888276 in both
arms. Ten times the base-ten logarithm of reference over error
reproduces the score to 0.00001 dB. This explains the burst log,
not the minimum delivered score in [891](quality891-results.md).

## Reproduction

Use the [891 prerequisites](quality891-results.md#reproduction)
and a modem checkout containing 8441166b4dd64f29d19ceba52734959649945981.
The [driver](probes892.py) builds temporary instrumented receivers
and uses the pinned local transmitter from the unpacked bundle.

```sh
python3 -B tests/sindri/90/probes892.py "$SOURCE" "$d"
```

Require exit zero, exact counts, scores and shares within 0.001 dB
and 0.001 percentage point respectively. Next move the doubling
onset to symbol 240 and check whether excess error moves to frame
7 instead of remaining at entry. No change to shipping logic.

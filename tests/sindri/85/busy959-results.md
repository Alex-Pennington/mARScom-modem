# 959 · The first pass can keep the receiver busy after the second recovers the marker

December 29 · Sindri · P0 I25 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0b01c3d83b8dedc54f452e6bce963d8a04b745da/SINDRI_STATUS.md)

**Preliminary.** The following sync fell inside the busy interval on both
pass A misses and neither agreement. Pass B selected the exact first
payload in every arm. None of those first payloads qualified as clean.
These are four synthetic inputs, each decoded three ways.

| Seed | A EOM bit | B EOM bit | A stop | Busy end | Following detection | Metric | Exact following reports | Clean following reports |
|---|---:|---:|---|---:|---:|---:|---|---|
| 9590101 | 7864 | 7864 | EOM | 24223 | 24301 | .546973 | all | all |
| 9590102 | absent | 8680 | input end | 38013 | 24282 | .679596 | probes | probes |
| 9590103 | absent | 7312 | signal lost | 38077 | 24282 | .497233 | none | none |
| 9590104 | 8432 | 8432 | EOM | 24226 | 24282 | .830213 | all | none |

Join at sample 24277, 9600 samples/s. Both inside peaks fell below
the direct threshold of .82. Probes reached a second 512-bit EOM
on 9590103 without emitting a report. Length alone cannot establish
correctness. Zero wrong clean or extra clean reports. The 12 paired
observations support the [review](https://github.com/Alex-Pennington/mARScom-modem/issues/85#issuecomment-8180823296)
on independent seeds. Keep the existing checks and probe option.
No candidate, streaming inference or rerun of the protected panel.

## Reproduction

From a full research checkout with main fetched, Python 3.12.16
and g++ 14.2 on Linux x86_64, run

```sh
git fetch origin main
python3 -B tests/sindri/85/busy959.py
```

[Driver](busy959.py) builds the pinned receiver in a temporary
directory. [Fixture](paired.cpp) uses continuous Poor 27 dB ordinary
6400S then 3200S. Arms −1, 0 and 1 mean off, direct and probes.
Read the first PASS as start, A and B bit offsets, B selected and A
stop. END gives the busy deadline. DET gives sample, metric, prior
deadline, inside flag and previous clean flag. Require exact table
results within .000001 metric and all first bytes equal. Next inspect
the private decision before the assisted rejection without emitting it.

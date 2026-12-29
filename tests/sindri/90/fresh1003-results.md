# 1003 · The frozen terminal fit misses both fresh noisy payloads

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/71c191e85a1320425dffd8d19c2ac935e623760d/SINDRI_STATUS.md)

**Preliminary · reject transfer.** On two previously unused 150S
Playback seeds, both intact controls remain exact and both noisy
inputs remain wrong. The native receiver indicated success and EOM
on all four. These are two more wrong stock deliveries in the same
synthetic stress family. The diagnostic scores payloads only and
does not make EOM decisions.

| Seed and input | PCM SHA-256 prefix | Native rolling / terminal errors | Uncapped equal | Frozen 1002 |
|---|---|---|---|---|
| 10030101 intact | b919883d301f0ef5 | 0 / 0 | 0 / 0 | 0 / 0 |
| 10030101 noise | 35eb7acb84ff75be | 25 / 25 | 32 / 28 | 35 / 36 |
| 10030102 intact | 59f2389dea44fda7 | 0 / 0 | 0 / 0 | 0 / 0 |
| 10030102 noise | 799fb915c684204e | 14 / 26 | 14 / 26 | 22 / 22 |

The [preselected weights](pairs1002-results.md) raise total rolling
errors from 39 to 57 and terminal errors from 51 to 58 versus stock.
Zero exact gains, zero exact losses, two persistent wrong payloads
for either output. No control loss. These four paired observations
do not estimate field rates. Do not advance this weighting.

## Reproduction

Use [968 setup](held968-results.md#reproduction) for the pinned
source and binaries. Only a new directory outside Git is needed.

```sh
FRESH=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/fresh1003.py "$D" "$FRESH" capture
```

[Driver](fresh1003.py) uses zero shift, 240 random bytes per seed
and sigma 30000 in the fixed disturbance window. It checks native
and observed stdout, emitted bytes, clipped sums and rolling replay.
Require the table and independent minimum-cost agreement. Omit
capture for analysis of saved traces. Next test whether the earlier
boundary constraints recur on these new errors without retuning.

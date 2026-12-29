# 796 · Preserve the 300S marker while testing the final repeat interval

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/34805f8a9b7442f429d13f535b943c0c9cc43c65/SINDRI_BACKLOG.md)

**Preliminary offline pass for ARM64 validation.** Compared with
the frozen [#95 replay](report780.md), two accepted wrong streams
became exact on the two fresh payloads. Both gains came from one
payload. No exact losses, new wrong deliveries, new bit errors,
prior edits, marker changes or remaining wrong passing payload
records. This is an offline shadow with stock pass flags, no
measured real-time receiver benefit.

| Group | Seed | Sigma | Step / ramp stock errors | #95 errors | Terminal errors | Accepted turns |
|---|---|---:|---|---|---|---|
| Discovery | 7950201 | 900 | 31 / 44 | 31 / 44 | 0 / 0 | step |
| Discovery | 7950202 | 900 | 56 / 43 | 56 / 43 | 0 / 0 | step |
| Fresh | 7960201 | 900 | 48 / 53 | 48 / 0 | 0 / 0 | neither |
| Fresh | 7960202 | 9000 | 16 / 4 | 16 / 4 | 0 / 0 | both |

All eight intact and amplitude dip controls were accepted exactly,
four in each group. Fresh accepted exact totals were 4/8 → 6/8,
two rejects unchanged. The rejected 7960201 ramp produced 270
stream bytes without EOM. The existing replay already restored
its prefix and marker. The terminal trial abstained. Exclude this
from any delivery credit and keep the overrun open. Stock file
results did not change. Both fresh accepted turns had file EOM
with 15 and 2 wrong bits respectively. No prevalence estimate.

[terminal796.py](terminal796.py) uses only the history through
first marker detection when the original replay has taken no
actions. Try its shortest minimum interval of width at least 90
in the last available pair, only if the marker arrived before
the twelfth feed. Discard a change to any earlier release or
first marker offset. Do not use the reference payload to decide.
No trial if the shortest optimum is narrower. No action on the
240-byte study is claimed.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/terminal796.py . ../cluster783
```

Use native 7277795, #95 core at 18d28ef, [795](early795-results.md)
239-byte arms at +3800 ms. This analysis reused the discovery traces.
Require all 16 rows and table above. After seed and arm read file
success, length, errors and stream success, length. Then read stock
tuple, original actions and replay tuple as in 794. Terminal action
gives window, bounds, cost, prior edits, marker and applied flag,
or None. Last are terminal errors, newly wrong bits versus replay,
marker and wrong passing payload records. For independent ARM64
tests require complete coverage and accepted improvement, no
marker or earlier release changes, introduced errors, wrong passing
payload records or exact losses. Separate baseline malformed outputs
and reject any acceptance credit for them. Report all adverse cases.

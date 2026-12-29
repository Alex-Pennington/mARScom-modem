# 773 · Power separates the simulated deep dips from paired controls

December 28 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/881793ecf913175f308cb447c5c5b7a0c2df3700/SINDRI_BACKLOG.md)

**Preliminary instrumentation only.** The signal that caused the
[772 false flip](paired772-results.md) was in the flagged group.
The frozen statistic also flagged four of four dips on disjoint
payloads, with zero flags on their 16 non-dip controls. No decoder
or correction was run. This does not establish a safe selector.

| Payloads | Dip flags | Dip ratios | Non-dip flags | Non-dip ratios |
|---|---:|---:|---:|---:|
| 7720101–104 | 4/4 | 0.0252–0.0462 | 0/16 | 0.5582–0.6171 |
| 7730101–104 | 4/4 | 0.0250–0.0283 | 0/16 | 0.5397–0.6059 |

Remove 12000 samples from each end. Compare minimum 480-sample
mean square against the median on the same grid at 120-sample
stride. Flag ratios strictly below 0.25. Pair aligned, advance,
delay and echo with the aligned dip. Delay is an extra control.
Conditions within payload share noise draws.

The dip scales noise along with signal. An independent noise floor
could mask the drop. Next move the fade before noise and vary depth
at fixed offsets. Keep the statistic frozen and track missed dips
separately from wrong payloads. The 7720104 echo is unflagged and
remains unresolved. Do not change the ongoing ARM64 comparison.

## Reproduction

Use the [771 local bundle](blocks771-results.md#reproduction) and
the extracted transmitter only. From the modem root run the
[power comparison](power773.py).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/power773.py "$B/appc_tx"
```

Require the table to 0.0001. Output gives group, condition, input
count, flags, minimum and maximum. Keep all waveforms outside Git.

# 767 · A shared channel estimate prevents two false flips

December 28 · Sindri · P0 I23-T · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a4dd10cde4063434e32f864aae9438f5cad3f93f/SINDRI_BACKLOG.md)

**Keep the score as a diagnostic.** Replacing the fitted level with
one shared 49-tap filter avoided both 766 losses and retained the
three corrections on one known payload. No independent gain. The
four observations of 7660103 still have one wrong bit each. The
selector retains the original bit at 1718 in all four. Trace the
actual wrong position before extending the search.

| Group | Stock exact | 766 exact | 767 exact | 767 gains / losses vs stock | New wrongs |
|---|---:|---:|---:|---:|---:|
| 7610104 | 1/4 | 3/4 | 4/4 | 3 / 0 | 0 |
| 7660101–104 | 12/16 | 11/16 | 12/16 | 0 / 0 | 0 |

This reuses the same paired observations that exposed the losses.
Conditions within seed are correlated. No receiver changes or
claim of held-out performance. All 20 score comparisons were
determinate. No protected recovery panel was rerun.

## Reproduction

Follow [766](stress766-results.md#reproduction) and reuse its cache.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/taps767.py "$d/cache766" "$d/stress766"
```

The [script](taps767.py) rechecks each old residual difference.
It fits least squares only where both templates agree throughout
the ±24 sample window, requires rank 49 and verifies that swapping
the templates negates the residual difference on excluded windows.
A positive difference selects the alternate. Require these totals
in group, inputs, stock exact, old exact, new exact, unknown, gains,
losses and displaced old exact order.

```text
taps 761 4 1 3 4 0 3 0 0
taps 766 16 12 11 12 0 0 0 0
```

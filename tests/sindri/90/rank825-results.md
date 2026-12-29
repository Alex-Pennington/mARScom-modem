# 825 · The trailing probe ranks better on one selected payload

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/87ab34467003e6cdf1aaa4e15895653488b1bdaa/SINDRI_STATUS.md)

**Advance trailing probe error to a disjoint diagnostic.** Negative
absolute repeat strength failed within-bit ranking at late timing.
Use the latest scored probe through the originating frame, available
at block commit. The last two frames use the last scored probe of
that block. No next block, truth or decoder outcome enters either
score. Labels and selection of these 12 positions use truth.

| Timing | Trailing pooled / within bit | Negative magnitude pooled / within bit |
|---|---:|---:|
| Early | 649/1080 · 52/68 | 708/1080 · 36/68 |
| Center | 560/960 · 31/58 | 637/960 · 38/58 |
| Late | 651/1144 · 36/60 | 602/1144 · 25/60 |

The [test](rank825.py) uses [824](probe824-results.md#reproduction)
unchanged. Run this after checking 824 and require the exact table,
only trailing passing, all three pure records exact on both receivers.

```sh
python3 -B "$p/rank825.py" "$d/824"
```

This is a correlated, selected contrast, with no decoder change or
delivery claim. For 826 freeze two disjoint payloads 8260101–102
at all three 812/813 timings with matched pure controls. Score all
180 block-7 positions, avoiding selection by outcome. Require both
AUCs strictly above 1/2 separately in all six noisy cells, full native
reconstruction and exact pure twins. Keep prior-probe results as
paired reference. Record file and stream outcomes separately.

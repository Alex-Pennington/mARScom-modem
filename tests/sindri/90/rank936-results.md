# 936 · Matched samples favor the correct prefix on twelve cuts from five seeds

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5edc4d134ab80dbe9d4b580159b9e24b465703e4/SINDRI_STATUS.md)

**Preliminary diagnostic only.** On 9240101 the lower PCM residual
belongs to the second prefix. The first prefix has five errors and
the emitted payload has two. On short 8080114 the best final prefix
already has the right bytes despite the two emitted errors. On the
remaining ten exact controls the first prefix wins. No ties.
The list uses only decoder inputs, with no reference edits.

| Seed or cut | Noisy winner by decoder rank | Noisy margin | Intact margin |
|---|---:|---:|---:|
| 9240101 | 2 | 10967594638 | 156667617916 |
| 9240102 | 1 | 11866205514 | 156671834841 |
| 8080114 long | 1 | 16659119921 | 156668828915 |
| 8080114 short | 1 | 11423424115 | 156668828915 |
| 9340101 | 1 | 151144614328 | 156669307924 |
| 9340102 | 1 | 17616131010 | 156670592520 |

Every intact winner ranks first. Each [935](list935-results.md)
list through second place contains exactly two words. Margin is
runner-up minus minimum [full PCM cost](full933-results.md), rounded
to the nearest unit. The 8080114 cuts have the same pre-conversion
PCM but different noisy rivals. The two failures informed development.
The two disjoint [934](coverage934-results.md) pairs contain no
failures. These are dependent comparisons, with no held-out gain
estimate. The receiver does not have the original aligned transmitter
samples, known payload length and matched channel assumed here.
No receiver implementation, release rule or ARM candidate. Next
stress timing alignment before considering a receiver-domain score.

## Reproduction

Use [935 setup](list935-results.md#reproduction) and the same D
directory as [903](play903-results.md#reproduction). From modem root

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/rank936.py "$D" "$FRESH" "$CACHE" "$SHORT" "$PAIRS"
```

Require the [driver](rank936.py) to exit zero, twelve True results,
list widths and winners as above, and margins within one unit.
Temporary captures and rendered signals stay outside Git.

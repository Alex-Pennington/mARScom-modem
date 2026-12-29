# 899 · The exact delayed observation barely enables update 196

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4215be6c8ef688a9994a98188b3032b6bdac18ba/SINDRI_STATUS.md)

**Preliminary association on two payloads.** The native receiver
skips update 196 on all seven wrong outputs, including the three
where 186 runs. Both updates run on all nine exact outputs. This
separates the observed stock outcomes on this small selected set.
It does not establish a receiver rule. The [forced pair](pair898-results.md)
and [single exchanges](single897-results.md) already show that
changing 196 alone need not repair the error.

| 7700114 | Distance 186 | Distance 196 | Flags | Stock errors | After offline comparison |
|---|---:|---:|---|---:|---:|
| 855 aligned | 1.023834 | 1.207801 | 00 | 1 | 1 |
| 855 advance | 1.020109 | 1.248572 | 00 | 1 | 1 |
| 855 delay | 1.009949 | 1.188256 | 00 | 1 | 1 |
| 855 echo | 1.044105 | 1.244534 | 00 | 1 | 1 |
| 810 aligned | 0.969801 | 1.016610 | 10 | 1 | 0 |
| 810 advance | 0.961317 | 1.070174 | 10 | 1 | 0 |
| 810 delay | 0.956783 | 0.999608 | 11 | 0 | 0 |
| 810 echo | 0.988540 | 1.050450 | 10 | 1 | 1 |

Distance is the magnitude of the decision residual divided by
[0.35 times minimum constellation spacing](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L2076).
The receiver adapts below one unless frozen. No freeze occurred
through symbol 208. All errors were at bit 1252. All 16 EOMs
were clean. The eight corresponding 8860101 controls remained
exact with both distances below 0.45. File and stream matched.
These are new trace fields on [885](cross885-results.md) and
[886](paths886-results.md) conditions plus two aligned controls.
No independent rate claim, threshold change or ARM result.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/distance899.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](distance899.py) exit zero, exact flags and counts,
distances within 0.000001. Next challenge the two observed wrong
patterns on disjoint seeds and crossed controls. Reject each
pattern on any clean exact collision. Keep nonclean cases excluded.

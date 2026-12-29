# 890 · Feedback weights alone reverse the decision in both directions

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5c7768d2058b7b7b4b3aca0c64e3b308183a219d/SINDRI_STATUS.md)

**Localize this sign change to the feedback coefficients.** Replay
the [889](symbol889-results.md) equalizer at symbol 208 without
updating later symbols. Swap one component between reference and
earlier reversal, then repeat in reverse. Only the feedback weights
cross the bit-1252 decision boundary in either direction. The past
decisions are identical. Maximum absolute difference in unrotated
input is below 3e−16. No receiver can assume access to the other
state. These swaps are diagnostics on a selected pair.

| Component borrowed | 7700114 reference | Earlier reversal | 8850101 reference | Earlier reversal |
|---|---:|---:|---:|---:|
| Samples | −0.013419 | +0.002032 | +0.371026 | +0.376399 |
| Phase | −0.013356 | +0.001973 | +0.372481 | +0.374965 |
| Feedforward weights | −0.013561 | +0.002178 | +0.388344 | +0.359101 |
| Feedback weights | +0.002116 | −0.013502 | +0.357646 | +0.389779 |
| Decisions | −0.013419 | +0.002032 | +0.371026 | +0.376399 |

Each column starts from its named observation and borrows from
the other observation of the same seed. Positive unit-variance
distance margin favors truth. The independent Python dot product
recovers the native complex symbol within 1e−12. Both paths yield
identical state, original observer traces and stock payloads.
The [equalizer](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L83-L103)
adapts jointly. This does not isolate the training step or imply
a gain from disabling feedback. Keep the existing vetoes.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/state890.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](state890.py) exit zero, equal decision history,
signed margins within 0.000001 and the same crossings. Next for
I23-T, divide the earlier window into nonoverlapping halves and
locate the first differing decision-directed update. Test whether
one half reproduces the sign change in isolation before generalizing.

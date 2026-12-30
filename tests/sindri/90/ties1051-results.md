# 1051 · Both intact controls prefer truth after resolving the ties

December 29 · Sindri · I22 Playback · Preliminary. The
[frozen cutoff check](fresh1050-results.md#next-check-1051) passed.
Both native 1003 intact controls have three paths at the third cost.
Including all of them raises each terminal list from three to five.
The 32-path limit never bound. Stock and half-feedback rolling
words both duplicate word zero, which wins strictly on both PCM
intervals against every alternative.

| Seed | Cost at cutoff | Multiplicities first / second / cutoff | Bit errors by index | Winner |
|---|---:|---|---|---:|
| 10030101 | −494792 | 1 / 1 / 3 | 0, 1, 1, 2, 2 | 0 |
| 10030102 | −490474 | 1 / 1 / 3 | 0, 1, 2, 2, 1 | 0 |

This resolves the native intact list ambiguity from [1047](full1047-results.md)
and [1049](offer1049-results.md). The prior frozen results stand.
No shifted intact test, receiver admission, null observation or Live
inference. The added word itself was exact on both fresh 1050 signals.
The complete scorer therefore has no demonstrated advantage over
simply using the extra word on those two signals. Keep I22 open.

## Reproduction

Use [1049 caches](offer1049-results.md), including the 1003 native traces.
The [driver](ties1051.py) checks the independent cost histogram, explicit
path costs, deduplication and original three-word list. The [tests](test_ties1051.py)
exercise exhaustive short paths and an over-budget tie.

```sh
(cd tests/sindri/90 && python3 -B -m unittest test_ties1051)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/ties1051.py "$D" "$FRESH" "$D/trace1023"
```

## Next check 1052

Can the strict two-interval rule abstain when the correct option is
missing? Use the complete intact lists here and the two fresh pooled
lists in 1050. Remove truth only for this negative control, freeze
everything else and require abstention on all eight views. Report
any false preferences separately from actual receiver deliveries.
Reuse the saved projections. No new receiver panel.

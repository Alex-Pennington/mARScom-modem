# 973 · Thirteen later steps explain six changed early decisions with identical full prefixes

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/8aaab2a00728fce496e3c4e5be7ccd71063b2770/SINDRI_STATUS.md)

**Preliminary.** On 9680101 the reverse exchange from
[972](groups972-results.md) restores the original best full prefix
bit for bit, including all 32 errors. The rolling output still
differs at six decoder bits. Restoring just steps 706 through 718
after the divergence is sufficient to reproduce the original
rolling word. Earlier context alone and the later tail alone fail.
This reproduces a wrong output. It does not recover the payload.

| Additional zero-delay context | Early errors | Early differences from zero | Full differences from zero |
|---|---:|---:|---:|
| None | 31 | 6 | 0 |
| Before 632 | 31 | 6 | 0 |
| From 706 onward | 29 | 0 | 0 |
| Both sides | 29 | 0 | 0 |
| 706 through 718 only | 29 | 0 | 0 |
| From 719 onward only | 31 | 6 | 0 |

Bits 673, 677, 678, 680, 682 and 684 have decision steps 707,
711, 712, 714, 716 and 718 under the 34-step lookahead. The short
interval was selected from these observations. It need not be
minimal. All six 9680102 controls stay exact. Preserve the veto.

## Reproduction

Reuse the [968 setup](held968-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/context973.py "$D" "$HELD"
```

[Driver](context973.py) holds steps 632 through 705 at zero-delay
values in every arm. Require the table, exact index lists, all 12
native rolling comparisons and exact controls. No fresh trials.
Next check each successive right extension to distinguish a single
change from multiple reversals. Keep wrong early releases open.

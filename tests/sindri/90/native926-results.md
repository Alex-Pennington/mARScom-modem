# 926 · Native history confirms unanimous error on 9240101

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/36f4516f0fc7cf7e2fbd476b1b7f7cdc5079e671/SINDRI_BACKLOG.md)

**Keep the veto on agreement.** On [924](fresh924-results.md)
the pinned Viterbi decoder's own history yields 27 of 64 retained
paths wrong at decoder bit 653 and **64 of 64 wrong at 656** at
their respective release times. These paths can share ancestry.
This is one observed decision, not 64 independent errors.

The best full prefix ends with errors 645, 647, 649, 653 and 656.
Direct re-encoding confirms that path costs 98 units less than truth.
Both paths rejoin well before the end. In contrast to the [920
loss](stock920-results.md), waiting for the final prefix would
introduce three more errors on this payload. Reject longer traceback
as a universal repair. No proposed decoder.

| Input | Wrong emitted | Nonunanimous releases | Full prefix wrong | Prefix minus truth |
|---|---:|---:|---:|---:|
| 9240101 noise | 2 | 39 | 5 | −98 |
| 9240102 noise | 0 | 21 | 0 | 0 |
| Each intact | 0 | 0 | 0 | 0 |

All four final state minima unique. All 7680 payload decisions and
the exact sets of nonunanimous positions matched independent replay.
Two synthetic pairs. This new observation concerns the existing
stock wrong-accept mechanism. No new build comparison or field rate.

## Reproduction

Use [924 setup](fresh924-results.md#reproduction). Run from modem root

```sh
python3 -B tests/sindri/90/native926.py "$D" "$FRESH"
```

Require [driver](native926.py) exit zero and exact counts. The
temporary header walks all terminal states before each traceback.
Next decompose the five-bit rival cost and check whether removing
one adverse contribution changes the emitted decision without
introducing errors on exact controls. Diagnostic only.

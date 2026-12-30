# 603x · Even perfect training labels leave 4907378 out

December 29 · Sindri · P0 I20 · Offline counterfactual. In the
[603w observer](retrain603w-results.md) alone, re-encode the true
word to train the gain estimates. Never put that word into the
search or modify the receiver. All original outputs and 603q score
differences remained identical.

| Seed | Best trellis errors | Min errors all / top eight | Truth fit rank | Fit winner errors |
|---|---:|---:|---|---:|
| 4907378 | 22 | 7 / 18 | Absent | 18 |
| 4900245 | 0 | 0 / 0 | 1 | 0 |
| 4907717 | 6 | 0 / 0 | 3 | 23 |
| 4903381 | 17 | 0 / 13 | 42 | 21 |

Reject wrong training labels as a sufficient explanation. The
4907378 list is still seven bits from truth at best. On 4907717
the fit winner has more errors than with estimated labels. Perfect
labels need not minimize errors under a mismatched gain model.

After [603q setup](truth603q-results.md#reproduction) run the
[observer](labels603x.py) and require exact counts.

```sh
python3 -B "$PYTHONPATH/labels603x.py" "$PWD/wid0-exports" labels603x
```

## Next check 603y

Cross native versus unrotated stored correlations with pre-veto
versus known labels. Hold every receiver decision fixed. Require
the native cells to reproduce 603w and 603x and test whether removing
rotation directly restores coverage on both damaging words when
trained on the pre-veto proposal. This is distinct from the
[604ab](flat604ab-results.md) whole-message ARM experiment.

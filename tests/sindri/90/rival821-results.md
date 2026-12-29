# 821 · The missed 150S error survives removal of any one adverse metric

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/8f337342d32dfb8fbde0bed93b06dfbef20e5680/SINDRI_STATUS.md)

**A closed alternate path is strictly cheaper.** On late noisy 8120104
the rolling decoder and the full prefix survivor both differ from truth
at 650, 652, 654, 658, 659, 660 and 663. This path separates at bit
650 and rejoins by 669. It changes 12 of 180 combined metrics, with
cost −158 relative to truth. Removing any one contribution cannot
restore truth as the best path. Even removing −127 leaves −31.

| Same payload | Cost of that path relative to truth | Cheapest closed rival |
|---|---:|---:|
| Early noise | 503 | 175 |
| Centered noise | 735 | −9 |
| Late noise | −158 | −158 |
| Three matched clean controls, each | 1524 | 1270 |

Erasing local metric 41 or 55 in the late counterfactual retained all
seven wrong decisions. Erasing 66 left six errors but introduced a new
one at 661. The count masks damage. Do not apply this erasure. All
three strongest erasures retained the same cheapest closed rival.
These are controlled offline calculations on a selected wrong release,
with no change to receiver behavior.

Use the [813 environment and logs](center813-results.md#reproduction).

```sh
python3 -B "$p/rival821.py" "$d/813" "$d/812"
```

The [checker](rival821.py) re-encodes the observed survivor and truth
and compares direct costs with forward and backward searches. Match
the table and indices exactly. Inspect the four underlying repeats to
test whether clipping is essential to the negative margin.

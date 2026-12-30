# 603ac · Two full repairs, but the known exact loss remains

December 29 · Sindri · P0 I20 · Preliminary. **Reject this rule.**
[Frozen comparison](support603ab-results.md#next-check-603ac).
On a predictive veto, re-encode the pre-veto winner, train on the union
of active fingers and use the first closed path only if its fit beats
the winner and its prediction beats the retained word. No reference
labels in the scratch receiver. The three arms share one waveform.
Stock and prediction matched all 15 normalized archive pairs. Every
arm identified WID 0 and returned EOM at the correct bit count.

| Case | Stock errors | Veto errors | Trial errors |
|---|---:|---:|---:|
| 4907378 | 6 | 29 | 0 |
| 4900245 | 30 | 49 | 24 |
| 4907717 | 24 | 1 | 1 |
| 4903381 | 26 | 5 | 5 |
| 4806902 | 0 | 17 | 17 |
| 4802289 | 25 | 20 | 20 |
| 4909383 | 2 | 0 | 0 |
| 4805531 | 7 | 0 | 0 |
| 4805705 | 22 | 0 | 0 |
| 4804540 | 21 | 20 | 20 |
| 4804665 | 23 | 22 | 0 |
| 4906068 | 20 | 0 | 0 |
| 4906088 | 24 | 0 | 0 |
| 4905275 | 23 | 17 | 17 |
| 4905371 | 25 | 22 | 22 |

Against veto, 5 → 7 exact, two gains, zero losses, one changed
wrong. Against stock, 1 → 7 exact, seven gains and one loss.
The final eight are disjoint archived controls selected by outcome.
The only gain there is 4804665. No rate inference or fresh panel.
4900245 recovered block 4 but retains the 24 errors in block 3 shared
by both baselines. 4806902 repeats the known #39 failure. No new
regression against veto and no ARM eligibility.

## Reproduction

After [603q setup](truth603q-results.md#reproduction), run the
[paired decoder](select603ac.py) with a new scratch directory.

```sh
python3 -B "$PYTHONPATH/select603ac.py" "$PWD/wid0-exports" select603ac
```

Require all counts, same-veto false only for 4907378, 4900245,
4804665. The last two event fields test equality to the retained
and stock words respectively. Draw order mimics each export locally
on x86_64. This is not a new ARM run.

## Next check 603ad

The union path matched stock on 4806902 and on the harmful first
veto of 4802289. It matched the retained word on the helpful second
veto and all five verified repairs here. At a veto, allow exact
word agreement with stock to retain stock, otherwise keep 603ac.
Test only the two affected anchors and four lowest stock error
single-veto repairs per architecture outside this set. Break ties by
seed. Require the two restored exacts and no lost repair or endpoint
change. Stop at the first loss. Before any preliminary receiver pass,
investigate the changed wrong on 4900245, test fresh paired controls
and retain all prior integrity gates.

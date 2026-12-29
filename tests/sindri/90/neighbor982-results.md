# 982 · Correcting six neighbors on each side reproduces all eleven oracle choices

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3bcf143ee6bef77e9488182196ed5f1a48207040/SINDRI_STATUS.md)

**Oracle diagnostic only.** Keep the two tested bits untouched and
replace their six preceding and six following decoded neighbors
with reference bits. On the same 11 selected pairs, matched
scoring now selects truth 11/11 versus [3/11](local981-results.md)
with the original neighbors. Replacing every other bit gives the
same choices. These are 11 overlapping local decisions on four
timing inputs from two payloads. No receiver has the correction
information used here.

| Input | First bits | Number of neighbor errors removed per pair | Selected XOR in both conditions |
|---|---|---|---|
| Clock | 659,662,665,673 | 3,5,7,8 | 1,0,1,0 |
| Joint | 643 | 0 | 2 |
| Zero | 661,668,673 | 6,5,3 | 3,0,1 |
| Positive | 636,665,668 | 6,5,5 | 1,3,0 |

The minimum local and full margins were 11812752055 and 11843727992.
Maximum fitted endpoint error was 0.042975 sample in each condition.
Surrounding errors can reverse the ranking. This comparison alone
does not isolate the effect of refitting the alignment or show that
both sides are necessary.

## Reproduction

Use [979 setup](split979-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/neighbor982.py "$D" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD"
```

[Driver](neighbor982.py) checks all four PCM digest prefixes,
the native emission and a positive winning margin. Require exact
table, minimum margins within one unit and maximum endpoint errors
within 0.000002 sample. Next freeze a common alignment from the
stock word and vary each side independently.

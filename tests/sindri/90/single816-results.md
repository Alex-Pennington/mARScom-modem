# 816 · No one changed metric explains the three divergent bits

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d53767420122b1fcf94a1a302cc22cf539de0f31/SINDRI_STATUS.md)

**Reject single-metric attribution.** On centered noisy 8120104,
none of 89 changes alone reproduced the file payload from the stream,
and none of 89 individual reversals of the substituted block restored
the stream payload. No single change in either direction moved bit 684.
All 472 single-coordinate replays across the eight retained inputs
kept the first EOM at 1920. There were four independent payloads.

| Positions changed from starting payload | Forward | Reverse |
|---|---:|---:|
| None | 84 | 68 |
| 667 and 682 | 1 | 1 |
| 657 | 2 | 1 |
| 657, 667 and 682 | 1 | 9 |
| 686 | 1 | 10 |

The table covers 8120104 noise alone. Two forward perturbations each
introduced two new bit errors on the already corrupt input. Across
the other three noisy inputs all 294 perturbations were silent.
Each clean twin had zero changed combined metrics. This intervention
takes individual values from two naturally different weight schedules.
The mixed arrays need not be attainable under one physical SNR.

Use the retained [815 captures](scale815-results.md#reproduction).
The [analysis](single816.py) first requires native input and output
parity, then changes a single element of the 180-element combined block
and checks all 1920 decisions plus marker. Forward starts on streaming
data. Reverse starts after the full block 7 substitution, keeping the
rest of the stream unchanged.

```sh
python3 -B "$p/single816.py" "$d/815" "$d/813"
```

Match all counts exactly. Test the cost of forcing each divergent bit
through its actual commitment step. Distinguish strict wins from ties
and check accumulated evidence along competing paths before assigning
a cause to any one position.

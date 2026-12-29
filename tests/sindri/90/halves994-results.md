# 994 · A midpoint split still fails twice and an oracle fit damages its control

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f9d14a9e97ed2ff6abd9f735836612926878913c/SINDRI_STATUS.md)

**Preliminary offline rejection.** Giving each 45-bit half of block 7
its own four nonnegative copy weights with equal total does not fix
either of the [993 exclusions](cone993-results.md). For the remaining
delay, one truth-selected fit wins terminal scoring but leaves five
rolling errors. Applying that fit to the matched exact seed causes
19 rolling errors and 20 terminal errors. This is a counterexample
to transfer of this particular oracle fit. No candidate was enabled
or delivered, and no change in live performance was tested.

| Timing on 9680101 | Weighted sum of rival vectors, first half | Second half | Outside | Upper bound |
|---|---|---|---:|---:|
| zero | −3052,−3128,−4352,−3100 | 2308,2958,2846,2932 | 0 | −376 |
| positive | −622,−648,−608,−648 | 254,306,292,64 | 0 | −1208 |

For weights summing to four per half and unit weights elsewhere,
four times the sum of the two coordinate maxima plus the outside
entry bounds the combined rival excess cost from above. The
multipliers are nonnegative integers. A negative upper bound
forces a strictly better rival for every allowed choice.

At negative delay use (126,180,0,94) and (0,163,164,73), with
100 outside. Minimum excess is +11228 on target and −41912 on
9680102. Equal weights of 100 preserve all three controls with
minimum excesses 31400, 33200 and 24600 and zero rolling errors.
The same equal weights on targets reproduce [991](wide991-results.md).
Two correlated seed families, no population inference.

## Reproduction

Use [993 prerequisites](cone993-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/halves994.py "$HELD" "$REPEATS"
```

[Driver](halves994.py) checks the integer bounds and prints minimum
gaps, rolling and terminal errors, including cross-transfer in both
directions where fits exist. Require negative certificates twice
and check the stated weights for transfer. Next relax equal totals
while retaining fixed overall weight and unchanged exterior.

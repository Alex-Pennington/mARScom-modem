# 603o · Same-direction delay still loses a repair

December 29 · Sindri · P0 I20 · Preliminary. Reject same-direction
substitution. [Plan](neighbor603n-results.md#next-check-603o) and
[executable](direction603o.py). Use the same two fixed words as 603n
and hold the sample guard independent of the template delay. Each
column uses the indicated magnitude in the guard calculation, including
the exclusion during prediction. All six diagonal checks match the
native-support rescores exactly.

| Delay on 4901529 | Guard 11 | Guard 16 | Guard 27 |
|---|---:|---:|---:|
| −27 | −0.005479 | −0.007412 | −0.008704 |
| −16 | −0.007387 | −0.008342 | −0.007128 |
| −11 | −0.005292 | −0.007666 | −0.009174 |
| +11 | +0.003321 | +0.004072 | +0.005135 |
| +16 | −0.000640 | −0.000677 | −0.000453 |
| +27 | −0.006121 | −0.007098 | −0.007543 |

Only +11 reverses the veto, under every guard. Holding the original
direction avoids that reversal. All six disjoint repairs reproduced
the normalized exports and yielded unique fits. Only five retained a
nonpositive margin. On ARM-origin 4803131 the lag moved −15 to −27
and the margin moved −0.003671 to +0.002962. This would restore a
two-bit error in 304 bits. No selection by guard or direction can be
recommended from this diagnostic. No production or ARM validation change.

## Reproduction

After [603n](neighbor603n-results.md#reproduction) in the same private scratch

```sh
python3 -B "$PYTHONPATH/direction603o.py" "$PWD/wid0-exports" direction603o
```

See the [one-sample follow-up](local603p-results.md).

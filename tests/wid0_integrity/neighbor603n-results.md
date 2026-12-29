# 603n · A neighboring delay can undo a correct repair

December 29 · Sindri · P0 I20 · **Reject unrestricted substitution**.
Preliminary offline diagnostic using [verified export rows](lineage603-results.md)
and [local instrumentation](neighbor603n.py). No receiver policy changed.

For each fixed proposal take the nearest two other words whose passes
agree and whose quality is at least 0.32. Break distance ties by earlier
position. Fit one signed integer delay by maximizing summed normalized
two-path scores over magnitudes 8 through 31 with common support. Abstain
on a tie or missing neighbor. At the selected delay use the original
prediction support for that delay. Positive margin would keep the stock
overwrite, otherwise the veto stands. Neither proposal enters the fit.
This can use future observations and cannot establish live performance.

| Seed and symbol position | Native lag | Native margin | Fitted lag | New margin | Needed |
|---|---:|---:|---:|---:|---|
| 4802289 at 1152 | 8 | −0.002511 | 9 | +0.003924 | Keep |
| 4802289 at 6272 | 8 | −0.051349 | 11 | −0.062883 | Veto |
| 4806902 at 3136 | −20 | −0.002368 | −19 | +0.002696 | Keep |
| 4909383 at 13248 | 20 | −0.010372 | 18 | −0.054657 | Veto |
| 4901529 at 5568 | −27 | −0.008704 | 11 | +0.003321 | Veto |

All four [selected signs](split603-results.md) separated. All four
disjoint first repairs from sign603 retained negative margins. For the
remaining single-veto primary WEE repairs per architecture take two with
fewest stock bit errors and two with shortest payload, breaking ties by
the other metric then seed. Exclude the x86 pilot. Only 7/8 retained
their repairs. On x86-origin 4901529 the single reversal would restore
three errors in 280 bits. Both normalized arms matched the exports on
all 15 local replays. All 16 native margins matched exactly on rescore.
These are conditional counterfactuals, without re-ranking or a new
end-to-end decode. No independent gain or ARM candidate.

## Next check 603o

The two neighbors of 4901529 prefer −16 and +11 separately. Restricting
the search to the native sign gives −16 and −0.008342. That post hoc
restriction preserves all observed signs. Cross lag and evaluation guard
on this one example to isolate sample support from path direction.
Challenge the same-sign fit on the next three lowest-error WEE repairs
per platform excluding all 15 cases. Require six unique fits and six
nonpositive margins. Reject on any reversal. Full blind fresh paired
decoding and preservation of all integrity controls remain mandatory.

## Reproduction

After the [build through order523](lineage603-results.md#reproduction)
in private scratch, with a new output directory, run

```sh
python3 -B -m unittest test_neighbor603n
OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/neighbor603n.py" "$PWD/wid0-exports" neighbor603n
```

Use the exact margin sign. Values shown are rounded to six decimals.

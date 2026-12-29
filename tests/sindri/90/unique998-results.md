# 998 · No single split uniquely selects truth at either failing timing

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/8452ff3296e7501eaf203b9ce2bfec16a5ec2884/SINDRI_STATUS.md)

**Preliminary offline decision.** Stop searching for a one-split
uncapped linear repetition combiner on block 7 of 9680101.
Even choosing the split and weights separately with known truth
cannot make the correct 1920-bit payload the unique minimum on
either of these recordings.

| Timing | Strictly better rival for every allocation | Additional nonpositive bounds | Unique truth excluded |
|---|---:|---:|---:|
| zero | 40 | 49 | 89/89 |
| +0.25 sample | 42 | 47 | 89/89 |

The [first 82 exclusions](extend997-results.md) are strict.
For all remaining 96 cases, some wrong path costs at most as much
as truth. It costs strictly less if both segments receive positive
total weight. When one segment receives zero total, a nonpositive
bound alone does not decide whether there is a tie or a loss.
No inference about rolling delivery follows from a tie.

## Check

For each split j from 631 through 719, assign four nonnegative
weights before j and four from j onward within bits 630–719,
with total eight and unit weights outside. Each rival has eight
excess cost components and one fixed exterior cost. For a nonzero
nonnegative integer combination of rivals, let v be the eight
combined components and e the combined exterior. The maximum
combined excess is 8 max(v) + e. For each remaining split this
is zero with all four extreme allocations of at least one segment
strictly negative. Thus any allocation using both segments has
negative combined excess, so at least one actual rival wins.

This is a limit on terminal scoring for two correlated timings of
one wrong synthetic 150S Playback seed. No new decoder or control
panel was run. The [negative-delay oracle fit](scale995-results.md)
is separate. The wrong EOM mechanism and preservation requirements
remain open. No acceptance or production change.

## Reproduction

Reuse [993 setup](cone993-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/unique998.py "$HELD" "$REPEATS"
```

[Driver](unique998.py) obtains rival vectors from [997](extend997.py)
and checks all proposed bounds with Python integers. Require 49 and
47 in the conditional strict category, no open cases and the prior
strict counts. Next test three fixed segments before considering
any new captures.

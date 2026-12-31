# 604jm · The common blend still fails after releasing digit 27

December 30 · Sindri · P0 I01 / R03 · preliminary mechanism study.

**A unique correct plurality remains impossible through 26 releases**
on 40126412/8 in this order. The [25-release proof](challenge604jl-results.md)
relied on two unavoidable wrong votes. Both can now change. A new
joint check rules out all ways for the same weights to give truth
enough votes while displacing the wrong leader.

[Plan](challenge604jl-results.md#next-check-604jm) ·
[code](release604jm.py) · [checks](test_release604jm.py).

## What changed

Release transmitted digit 27 (zero-based), leaving 30 digits free
including four ties. Independent bits can still give truth seven
votes. Pairing the bits leaves the same six eligible paths.
At most three can win simultaneously with one common blend.
The previous triple of 253, 547 and 644 remains feasible. Fixing
digit 27 fully compensated instead reduces that maximum to one.

Every one of the original leader's 175 winning paths now has at
least one paired choice where a rival beats it. This says nothing
about whether those choices can coexist. Re-enumerating the
relevant challenger sets gave three on 279, two on 280 and one
on 1500. The search includes every possible strict challenger
at each path's worst independent-bit extreme and retains only
those with a strictly negative paired leader margin.

## Joint exclusions

One vote cannot win uniquely with 1,536 paths. For a correct
triple the original leader must lose at least one of three
specified paths. For a correct pair it must lose at least one
of two. Intersect every possible correct subset with every
necessary strict challenger inequality under one common blend.

| Truth votes | Eligible subsets | Paths the leader cannot retain together | Challenger counts | Exclusions |
|---|---:|---|---|---:|
| 3 | 20 | 279, 280, 1500 | 3 + 2 + 1 | 120 |
| 2 | 15 | 280, 1500 | 2 + 1 | 45 |

All 165 distinct conditions have positive integer lower bounds
on a nonnegative sum of differences that would each have to be
negative. A scalar encoder checked their directions and minima
in transmitted order. The previous floor check now also rejects
truncated challenger lists and explicitly rejects paired equality
before reuse. All 40 prior exclusions passed again.

The result applies only to common per-digit blends with one
unique winner on every path. No production change, independent
performance estimate or new wrong delivery.

## Reproduction

Use the [604je setup](expand604je-results.md#reproduction).
This diagnostic used cached paired observations. The public driver
rebuilds one signal from this directory.

~~~sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B -m unittest test_release604jm test_floor604jk test_challenge604jl
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B release604jm.py
~~~

## Next check 604jn

Sindri · P0 I01 / R03. Reuse the stored 27-release independent
extrema from 604jb. Check which truth paths admit paired choices
and whether the three short challenger lists still permit a
complete exclusion. Establish the common truth ceiling first.
Bound any unresolved branches explicitly. No claim beyond checked
prefixes and no new waveform panel.

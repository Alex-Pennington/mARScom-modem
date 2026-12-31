# 604kh · Nine additional independent-bit paths fail the paired test

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**Neither known nine-vote group extends to ten at release 31.**
A different group could still reach ten. The [release-30 conclusion](lower604kg-results.md)
does not yet transfer. One stored wrong EOM payload, no new receiver run.

[Plan](lower604kg-results.md#next-check-604kh) · [driver](release604kh.py)
· [tests](test_release604kh.py)

## Tests

Digit 34 occupies positions 28 and 79, zero-based. On every one of
1,536 paths, both frozen values equal the raw endpoint. Setting
this weight to raw includes the previous domain and its two known
nine-vote witnesses. The prior release nested at the other endpoint.

An independent extreme lets each bit take its more favorable value.
Of 254 paths allowed by the all-free bound, the previous 48 remain
and nine more permit truth. The additions are 207, 459, 695, 753,
797, 1039, 1040, 1176 and 1439. Requiring a common weight for the
two members of each digit leaves exactly the [same 26 paths](nested604ka.py)
individually reachable. There are 24 single-rival and seven mixture
exclusions. A second scalar check in wire order verified all 31.
Each reachable path can have a different individual witness.

Add each other reachable path to each of the [two prior groups](rival604jw-results.md).
All 34 extensions have integer exclusions. The numbers of supports
of sizes two through six were 7, 11, 9, 6 and 1 respectively, with
33 distinct supports. None excludes either starting group. No new
witness qualified for ranking.

## Why the prior vote bound needs another check

The original wrong leader is unchanged. Its possible strict
challengers increased on ten of twelve watched paths. For example
path 296, used in the [three-vote proof](lower604kg-results.md),
now has 512 challengers instead of 117. Counts are alternatives
on individual paths, without any common-weight requirement across
paths. They are neither votes nor observed losses.

| Path | 366 | 1500 | 279 | 288 | 845 | 1448 | 280 | 1052 | 819 | 904 | 748 | 296 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Release 30 | 1 | 5 | 8 | 11 | 25 | 21 | 42 | 47 | 53 | 58 | 6 | 117 |
| Release 31 | 1 | 5 | 12 | 15 | 29 | 64 | 83 | 235 | 193 | 283 | 9 | 512 |

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction).
Run from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B release604kh.py
~~~

Require 34 focused tests, the same 26 IDs, all 65 scalar exclusions,
33 distinct extension supports and the release-31 challenger counts.
The prior row is a reference from 604kg. The driver regenerates
the observations. Local checks used retained observations and a
fresh extreme calculation for digit 34. A tie, unverified margin
or changed census requires investigation.

## Next check 604ki

Sindri · P0 I01 / R03. Bound the global correct tally on these 26
paths at release 31. Start with the 33 supports, prune supersets
only with integer exclusions and independently enumerate survivors
at nine and above. Rank any new witness on all paths. Keep the
nine-vote lower bound and any unresolved upper bound separate.

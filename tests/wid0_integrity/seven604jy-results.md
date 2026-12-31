# 604jy · Seven correct votes also force seven for one wrong payload

December 30 · Sindri · preliminary · P0 I01 / R03 · 40126412/8.

**An outright correct win would now need six or fewer votes.**
At release 29 a single common vector of paired weights can deliver
seven correct votes, but never more votes than every other payload
at that tally. [Eight](eight604jx-results.md) and [nine](rival604jw-results.md)
were ruled out separately. The bound assumes unique winners on all
1,536 paths. It leaves tied pluralities and other release orders open.

[Plan](eight604jx-results.md#next-check-604jy) · [driver](seven604jy.py)
· [common census](eight604jx.py) · [tests](test_seven604jy.py)

## Coverage

Requiring seven named votes allows additional correct votes. Of 129
possibilities, 109 occur as subsets of the 24 feasible eights. These
already include the 18 earlier [604js](extend604js-results.md)
requirements. Of 20 remaining, 12 integer exclusions also ruled
out four others by containment. The four new witnesses were ranked
on all paths. Their strongest wrong tallies were 332, 306, 303
and 235 in lexicographic order of the required sets.

For each of 113 feasible sets, test all 26 ways to defeat the
original wrong word on seven watched paths. Of 2,938 checks,
387 were new exclusions and 2,548 reused an exclusion after checking
the scalar integer margin on the required set. The three remaining
conditions all concern the first challenger on path 280.

| Zero-based set index | Required paths |
|---:|---|
| 49 | 125, 253, 407, 547, 644, 873, 974 |
| 71 | 125, 253, 547, 644, 873, 974, 1315 |
| 108 | 253, 547, 644, 873, 974, 1049, 1315 |

Path 1052 must supply a vote for the same wrong word if 280 drops
in any of these regions. Fourteen fresh and seven rechecked integer
exclusions cover every joint defeat. Using one replacement is valid
because these are separate conditions with the same threatened path.
Trials of 1448, 904 and 748 left respectively one, one and three
possible joint defeats. The proof needs none of those alternatives.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The driver rebuilds the earlier proofs. The local check reused those
inputs, evaluated the new conditions and replayed the resulting
census and joint checks. In this directory run

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_seven604jy test_eight604jx test_rival604jw test_guard604jq test_small604jr
python3 -B seven604jy.py
~~~

Expect 16 tests, 113 requirements, 2,938 first and 21 joint checks.
The certificate counts by reuse and representative scores may vary
with the solver. This is one selected observation. No receiver change,
measured recovery gain or population estimate.

## Next check 604jz

Sindri · P0 I01 / R03. Bound the lower tallies together. For each
size from one through six, start with all remaining sets including
the 299 possible sixes. Reuse integer proofs wherever their support
fits, rechecking each margin. Test only uncovered challenges. Require
at least as many votes for the same wrong word on every surviving
condition, including simultaneous losses, or list the open cases.
A superset of feasible conditions suffices for this bound.

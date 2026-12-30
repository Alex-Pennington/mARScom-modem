# 604cr · Coherent ordering cannot promote a reachable start into the top 64

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject all four orderings on the original proposals.** Even
combining them with the three native timing components leaves
at least 145 strictly stronger words ahead of each reachable
start under any ordering respecting strict dominance. This is
a bound on the [604cq search](bound604cq-results.md) with its
five-step limit and unchanged native move scores.

[Audit](ordering604cr.py) checks the five original blocks in each
arm, matching payload bits, the refined proposal and the recorded
[604ao](labels604ao-results.md) soft vector. It verifies both
[604bv](digit604bv-results.md) projections and deduplicates initial
words. Each ordering uses either four-way coherent digit scores
or the projected bit score, trained on first or refined labels.
These reuse the same received signal. No reference labels train
the scores. Count ties within 1e−10 against the target.

Each row gives the best attainable start rank for that block under
each ordering. The last column is the **minimum** count of rivals
strictly stronger in all seven components across the feasible starts.

| Seed / block | Arm | First digit | First bit | Refined digit | Refined bit | Dominators |
|---|---:|---:|---:|---:|---:|---:|
| 29126412 / 3 | 0 | 1245 | 726 | 1236 | 807 | 219 |
| 29126412 / 3 | 1 | 1253 | 756 | 1239 | 837 | 230 |
| 29126417 / 0 | 0 | 497 | 529 | 219 | 214 | 145 |
| 29126417 / 0 | 1 | 407 | 447 | 210 | 277 | 155 |
| 29126415 / 4 | 0 | 1145 | 1013 | 1095 | 958 | 727 |
| 29126415 / 4 | 1 | 992 | 1072 | 1079 | 1059 | 751 |

On 29126417 the best ranks all belong to native rank 1095, which
only reaches truth via a detour. On 29126415/4 a stronger wrong
word still wins. The other two blocks have no feasible start and
no rank. Neither this check nor the earlier timing bound rules
out other proposals or a different move score. No delivery gain.

## Reproduce

Use the [604cq](bound604cq-results.md#reproduce) and
[604ao](labels604ao-results.md) scratch directories. Expect
12 feasible start rows, two arms, exact ranks and counts above.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/ordering604cr.py" "$D" "$LABELS604AO"
(cd "$P" && python3 -B -m unittest test_ordering604cr test_bound604cq)
~~~

## Next check 604cs

Sindri, I01 / R03. Freeze four independent synthetic seeds
32126441–32126444 in order with channel settings copied from
29126412, 29126415, 29126416 and 29126417. Compare −4 dB with
+8 dB at identical payload, channel seed and noise draw order.
Use both 604ab arms, preserving receiver output. Check observer
parity. For each correct-length wrong EOM, identify affected
full words, whether recovery ran, and the minimum distance to
truth among the top 64 and all initial words. Treat partial
words separately. A fresh searched wrong word within ten flips
of the top 64 warrants the exact reachability check. No such
opportunity is inconclusive for that mechanism. Report missing
and invalid endpoints separately. Do not extend the sample
based on outcomes or infer a rate from four signals.

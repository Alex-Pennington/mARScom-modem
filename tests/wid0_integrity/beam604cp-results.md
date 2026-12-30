# 604cp · Width eight works only from the supplied near word

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject this search from the native leader.** On 29126417 block 0,
the initial winner has 21 errors and no improving one- or two-bit
edit. An eight-word beam recovers truth in four depths only when
given the seven-error start selected using known truth. Neither
experiment changes the receiver.

## Reachability and pruning

[Shadow search](beam604cp.py) checks baseline parity, native
scores and [604co](moves604co-results.md) scores wherever shared.
It reuses the native leader's 820 logged neighbors. For the supplied
start, independently reconstruct each observed frontier, keeping
the eight highest scoring unique improving children per depth
across all parents. Ties prefer the larger packed word. Keep the
best ever seen. Both arms agree.

| Depth | Distinct improving children | Best errors before / after pruning | Positions retaining a strict correction path | Incumbent errors |
|---|---:|---|---|---:|
| 1 | 8 | 5 / 5 | 2, 3, 4, 8 | 7 |
| 2 | 31 | 3 / 3 | 1, 5, 6 | 3 |
| 3 | 15 | 1 / 1 | 1, 2 | 1 |
| 4 | 7 | 0 / 0 | 1, 3 | 0 |
| 5 | 5 | 0 / 0 | 1, 4 | 0 |

Positions use the 604co subset graph and do not include routes
requiring temporary new errors. Truth can reappear from a lower
scoring parent. The search does not use those annotations for
pruning. The [frozen test](moves604co-results.md#next-check-604cp)
requires success from both starts. No independent validation triggered.

## Could a different high-ranked start work?

[Depth bound](depth604cp.py) uses at most ten changed bits in
five steps. Out of the 1,537 original entries per block, the
necessary distance condition holds for the following counts in
each arm. Meeting the condition does not establish reachability.

| Seed / block | Eligible | First eligible rank | Eligible in first 24 |
|---|---:|---:|---:|
| 29126412 / 3 | 7 | 198 | 0 |
| 29126415 / 0 | 17 | 12 | 1 |
| 29126415 / 4 | 6 | 108 | 0 |
| 29126416 / 2 | 3 | 94 | 0 |
| 29126417 / 0 | 9 | 196 | 0 |

The sole eligible top-24 entry is a strict-search dead end in
604co. The supplied start on 29126417 ranks 687 / 686 in native
order, 1,326 by original soft score and ninth / twentieth within
its 24-entry encoder state under those two rankings. This leaves
start selection unresolved.

## Reproduce

Keep the [604cl](local604cl-results.md#reproduce),
[604cn](parent604cn-results.md#reproduce) and
[604co](moves604co-results.md#reproduce) scratch outputs together
in one directory outside Git. Check exact tables and ranks.

~~~sh
P=tests/wid0_integrity
python3 -B "$P/beam604cp.py" "$D"
python3 -B "$P/depth604cp.py" "$D"
(cd "$P" && python3 -B -m unittest test_beam604cp test_moves604co)
~~~

## Next check 604cq

Sindri, I01 / R03. For the 42 distance-eligible starts per arm
bound all strictly improving paths of at most five radius-two
moves, including detours. The five-error start has no improving
neighbor. Every other eligible start has seven to ten errors and
can introduce at most one extra bit within the budget. At depth j
restrict to words within 2j flips of the start and 2(5−j) of
truth. Check original scores, both arms and unmodified output.
Report all feasible start ranks, paths requiring detours and
whether any of the first 64 can work even without beam pruning.
Use labels only to establish this bound, never for delivery.

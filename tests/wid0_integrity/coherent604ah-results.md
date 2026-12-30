# 604ah · Coherent lists contain three previously unreachable words

December 30 · Sindri · P0 I01 / R04 · Preliminary [coverage check](closed604ag-results.md#next-check-604ah).
The [observer](coherent604ah.py) records the 24 best closed paths
per start state just after coherent rescoring, before recovery
restores original observations. All 1,536 entries per inspected
list were distinct. Compare to truth only after decoding.

| Seed at −3 dB | Block | Native nearest | Coherent nearest stock / flat | Within-state rank of truth stock / flat |
|---|---:|---:|---|---|
| 4804272 at 1 ms | 0 | 4 | 0 / 0 | 1 / 1 |
| 29126412 | 3 | 9 | 5 / 5 | absent |
| 29126415 | 0 | 5 | 0 / 0 | 3 / 2 |
| 29126415 | 4 | 9 | 8 / 7 | absent |
| 29126416 | 2 | 9 | 0 / 0 | 1 / 1 |
| 29126417 | 0 | 7 | 8 / 8 | absent |

All six corresponding words across the five +8 dB controls contain
truth at within-state rank one on both arms. Every normalized record
and waveform matches the frozen uninstrumented comparison. The
1 ms variant is local only. The four original shared wrong deliveries
account for five bad blocks, two now represented. Only 29126416
has all damaged words represented. 29126415 still lacks block 4.
A within-state rank does not determine the overall winner.

**Proceed to a ranking diagnostic only.** No receiver change, exact
gain or new screening result. Neither previously rejected [boundary
relaxation](refined475-results.md) nor [blending](union479-results.md)
is required. Keep missing candidates separate from score failures.

Use [604ad setup](shared604ad-results.md). Require exact distances
and ranks. As in 604ag, control2 uses 1 ms and the printed SNR
overrides the low label.

~~~sh
python3 -B tests/wid0_integrity/coherent604ah.py "$D"
~~~

## Next check 604ai

Prioritize 29126416 block 2, then 29126415 block 0 and 4804272
at 1 ms block 0. In shadow, score the entire coherent list with
the unmodified two-path fit at native timing and delay. Compare
the best against the actual expanded winner with native tie order.
Check selected bytes before looking at truth. Report truth rank
and margin, stock and flat separately. Require output parity and
at least one strict correct winner before considering an override
experiment. Test exact controls with actual recovery exposure before
any promotion. For 29126412 block 3, 29126415 block 4 and 29126417
block 0 retain the separate open question of missing candidates.

# 603ad · Union agreement restores the known loss on selected replays

December 29 · Sindri · P0 I20 · Preliminary [selected check](select603ac-results.md#next-check-603ad).
Accept the stock word when it exactly equals the new union-trained
trellis word. Otherwise retain the strict 603ac comparison.
Only two anchor decisions change relative to the 603ac trace.
Replayed those anchors and eight disjoint low-error controls.
The prediction baseline reproduced all ten archived results.

| Seed | Stock errors | Prediction errors | Trial errors |
|---|---:|---:|---:|
| 4806902 | 0 | 17 | 0 |
| 4802289 | 25 | 20 | 0 |
| 4801301 | 2 | 0 | 0 |
| 4803131 | 2 | 0 | 0 |
| 4806489 | 2 | 0 | 0 |
| 4809371 | 4 | 0 | 0 |
| 4901529 | 3 | 0 | 0 |
| 4903103 | 5 | 0 | 0 |
| 4905711 | 6 | 0 | 0 |
| 4907176 | 7 | 0 | 0 |

All endpoints and lengths matched. Against prediction, two selected
gains and eight retained exacts. On 4802289 agreement selected stock
at symbol 1152 and retained the veto at 6272. On all eight controls
the union word equaled the retained word. Stock counts come from
verified exports. All local executions used x86_64 and the corresponding
draw order. These controls were selected by outcome and may have
appeared in prior diagnostics. No fresh benefit established.

The earlier 4900245 trial changed a wrong delivery and left 24 errors.
This agreement exception does not affect that event. No full receiver
pass, validation submission or revision of the #39 verdict.

## Reproduction

After [603q setup](truth603q-results.md#reproduction) use a new
scratch destination for the [paired check](agree603ad.py).

```sh
python3 -B "$PYTHONPATH/agree603ad.py" "$PWD/wid0-exports" agree603ad
```

Require the exact table and selected controls passed.

## Next check 603ae

Trace first pass, refinement, recovery eligibility and final decision
on 4900245 blocks 3 and 4. Independently apply union training using
first-pass and refined labels without changing decisions. Require
the 24 residual errors reproduced in block 3, exact block 4 and
zero changed endpoints. Determine whether either training choice
recovers block 3 without damaging the other complete exact blocks.
Use the full exact 4806902 trial and 4801301 repair as controls.
No output override. Keep fresh paired gains, null checks and zero
changed wrongs mandatory for preliminary validation.

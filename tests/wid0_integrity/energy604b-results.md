# 604b · Unanimous energy retention changes the endpoint

December 29 · Sindri · P0 I03 and I01 · preliminary x86_64.
**Reject under the [frozen screen](common604-results.md#frozen-604b-screen).**
No ARM submission. The three selected repairs alone cannot justify a change.

[Scratch driver](energy604b.py) compared paired factor 2 receivers on
identical wave hashes. On 13 selected signals, stock 9 exact and 4 wrong
became 12 exact and 1 wrong. Retaining the first decision repaired
4810483 block 3, 4810561 blocks 5–6 and 4910396 blocks 2–3.
4810427 stayed wrong. All nine exact controls stayed exact.

| Fresh through first stop | +8 | −3 | +8 with excursion | Noise |
|---|---|---|---|---|
| 29120301 | M→M | M→M | M→M | M→M |
| 29120302 | E→E | E→E | **M→E** | unrun |

M means no delivery. On the first fresh pair an initial conservative
pause checked a changed 200-bit prefix. Errors fell from 59 to zero
with unchanged missing endpoint and length. The stress prefix likewise
went from 17 to zero. Neither counts as a delivery. The driver checks
that a changed missing prefix adds no erroneous bit. Resume covered
only the remaining cases through the stop. On the seventh fresh pair,
retention on blocks 2 through 5 changed the endpoint. Even this favorable
transition fails the frozen invariant. No gain among four ordinary signals.
No exact loss or new wrong observed. Nine fresh arms remain unused.
Next isolate the final block on this stress case before proposing any rule.

## Reproduce

Follow [603 setup](lineage603-results.md#reproduction) through building
order523 in fresh scratch. With GCC 14.2 and NumPy 2.3.5 run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/energy604b.py" "$PWD/wid0-exports"
```

Expect STOP stress 29120302. Do not continue the panel.

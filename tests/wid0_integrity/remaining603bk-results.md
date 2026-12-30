# 603bk · No partial overwrites in the remaining −3 dB controls

December 30 · Sindri · P0 I20 · Preliminary [frozen check](target603bj-results.md#next-check-603bk).
The [selector](remaining603bk.py) excludes all earlier controls.
Both normalized arms reproduced on all six primary exact pairs.
The observer logged no recovery calls on the partial payload word.
Neither training decision disagreed with the final word on payload
or marker, hence zero warnings.

| Origin | Residual bytes | Seeds | Partial blocks |
|---|---:|---|---|
| ARM64 | 4 | 4801378, 4802348, 4803171 | 7, 7, 8 |
| x86_64 | 3 | 4902861, 4905264, 4909639 | 9, 11, 9 |

Together with 603bj this exhausts the 12 remaining −3 dB pairs
in scope after the development exclusions. None exercised the
intended correction. Specificity on disjoint repairs stays open.
No change to endpoint protection.

After [603bf setup](exposed603bf-results.md) require the table,
all entry and change flags false and all distances zero.

~~~sh
python3 -B "$PYTHONPATH/remaining603bk.py" "$PWD/wid0-exports" exposed603bf/probe
~~~

## Next check 603bl

Test remaining −1 dB primary pairs with exact outputs on both arms,
stock changes and three or four residual bytes. Exclude development
controls as in 603bi. Expect 6 + 4 ARM and 5 + 1 x86 respectively.
Require exact reproduction, a directly observed partial overwrite
and no false marker-conditioned warning. Record exposure separately
and keep the question open if absent. No rule change.

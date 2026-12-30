# 604da · Four coherent comparisons favor the changed wrong word

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject unanimous support.** It would veto the exact repair in
both arms and endorse the change from 27 to 22 wrong bits. Do not
interpret four comparisons from one observation as independent votes.

[Plan](score604cz-results.md#next-check-604da) ·
[check](support604da.py) · [tests](test_support604da.py).
Recover the three changed decisions from all ten arm/block pairs.
Freeze the incumbent and the new winner, with no reference selection.
Reconstruct the [four scores](ordering604cr.py) under the original
mask. Compare each new score minus incumbent. Require each difference
above 1e−10. Values rounded to three decimals.

| Seed / block / arm | Word | First digit | First bit | Refined digit | Refined bit |
|---|---|---:|---:|---:|---:|
| 29126412 / 3 / native | Exact | +0.585 | +305.184 | −130.006 | −241.337 |
| 29126412 / 3 / flat | Exact | −83.632 | +35.083 | −189.234 | −419.386 |
| 29126415 / 4 / native | Wrong | +329.029 | +790.938 | +327.332 | +941.431 |

The wrong winner strictly improves all four scores over its incumbent
and has a larger raw gain in every column than either repair. Its
[recovery margin](score604cz-results.md) is also larger. No common
componentwise nondecreasing acceptance rule on these five **raw
differences** can retain either repair and reject that change.
This does not cover signal-dependent normalization or different
observations. Only two distinct synthetic signals contributed changes.
No real message was repaired or damaged by this offline comparison.

## Reproduce

Use D, B and N from [604cy](novel604cy-results.md#reproduce)
after [604cz](score604cz-results.md#reproduce). Match signs and
decisions exactly and displayed values within 0.001.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/support604da.py" "$D" "$B" "$N"
(cd "$P" && python3 -B -m unittest test_support604da)
~~~

## Next check 604db

Sindri, I01 / R03. On 29126417/0 alone, start from the first 32
604cz additions by native score. Expand all 820 one- or two-bit
edits of each. Keep the best eight distinct strictly improving
children globally and expand once more. Keep the native incumbent
and compare against the best ever seen. Require exact selection
on both arms and native parity. If this fails, measure where the
first child within two errors ranks globally and within its own
parent. No supplied starts or reference-based pruning. Preserve
29126415/4 as a negative control for any later candidate.

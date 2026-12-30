# 604ba · No isolated timing finger supplies a missing word

December 30 · Sindri · P0 I01 / I04 · Preliminary [singleton test](finger604az-results.md#next-check-604ba).
**Stop displacement alone.** Neither first nor refined training
produced truth at any of 15 individual offsets on the three missing
words. That is zero exact opportunities across 45 masks per teacher,
on three previously selected blocks. Zero agreements on these
targets means agreement could not distinguish a correct option.

| Seed / block | Exact indices from first | From refined | Identical decisions |
|---|---|---|---|
| 4803830 / 9 | None | None | None |
| 4802302 / 4 | None | None | None |
| 4905275 / 1 | None | None | None |
| 4803156 / 1 | None | 4 | None |
| 4904881 / 0 | 9 | 9 | 9, exact |
| 4906350 / 9 | 4 | None | None |

The [enumerator](single604ba.py) computes both decisions before
grading. It checks the original full reconstruction and requires
center-only parity on the three targets. The sole agreement
occurs on a control. No claim about a false agreement rate.
No receiver changes or independent deliveries.

After [604ax capture](source604ax-results.md) require exact table.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/single604ba.py" source604ax
python3 -B -m unittest test_single604ba
~~~

## Next check 604bb

I01 / I04, Sindri. Remove dependence on estimated phase and teacher
labels. Run a closed-path decode using summed squared Walsh magnitudes
under center, union and all-finger masks. This differs from the
[604b](energy604b-results.md) vote on existing disagreements.
Compare global winners with truth and stock on all six blocks.
Require a newly exact target and no loss on the three controls
under the same mask for a standalone proposal. Compare uncollapsed
four-symbol scores on truth and winner to diagnose bit metric loss.
No selection by truth.

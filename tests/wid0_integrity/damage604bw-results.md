# 604bw · Direct digit choice displaces an exact repair

December 30 · Sindri · P0 I01 / I03 / R03 · Preliminary
[frozen challenge](digit604bv-results.md#next-check-604bw).
**Reject direct digit substitution.** It would lose the exact
stock word on 4906350, introducing 20 bad bits. On six selected
604ax words, 54 errors disappear but 55 new ones appear. Do not
advance to the 604ar challenge. No production or delivered change.

| Seed / block | Stock → digit errors | Repaired | Added | Still wrong |
|---|---:|---:|---:|---:|
| 4803830 / 9 | 19 → 15 | 12 | 8 | 7 |
| 4802302 / 4 | 23 → 19 | 13 | 9 | 10 |
| 4905275 / 1 | 23 → 17 | 14 | 8 | 9 |
| 4803156 / 1 | 23 → 24 | 9 | 10 | 14 |
| 4904881 / 0 | 6 → 0 | 6 | 0 | 0 |
| 4906350 / 9 | 0 → 20 | 0 | 20 | 0 |
| Total | 94 → 95 | 54 | 55 | 40 |

[Bit audit](damage604bw.py) uses recorded first labels, native masks
and 24 paths per state. The separate 22 aligned [604bq](fresh604bq-results.md)
words stay exact, including 30126412 high block 4. They do not
cancel the selected loss. Four unaligned signals remain ungraded.

## Can keeping stock in the list protect the exact word?

[Hold both words fixed](incumbent604bw.py) while changing only the
labels used to train the coherent scores. Entries are digit winner
minus final stock in percent of the sum of symbol score ranges.
Stock membership refers to the original first-label list.

| Seed | Stock present | First | Refined | Stock | Reference |
|---|---|---:|---:|---:|---:|
| 4803830 | No | +16.358 | +13.831 | +14.468 | +8.513 |
| 4802302 | No | +13.563 | +9.424 | +14.931 | +10.479 |
| 4905275 | No | +19.667 | +15.108 | +17.368 | +17.438 |
| 4803156 | No | +1.261 | −1.658 | −0.950 | −2.285 |
| 4904881 | Yes | +4.390 | +3.259 | +6.326 | +6.753 |
| 4906350 | Yes | +2.019 | −2.871 | +2.019 | +2.019 |

Stock was already available on the loss. Even correct labels favor
the wrong rival. The refined comparison reverses this one decision
but still favors all three damaging switches in the first three
rows. Neither keeping stock nor requiring positive margins under
both teachers suffices. No safety inference from these selected
cases or from reference labels.

## Reproduction

Use [604ax](source604ax-results.md) and [604bq](fresh604bq-results.md)
scratch. Require exact counts and margins within 0.001 percentage point.

~~~sh
export OPENBLAS_NUM_THREADS=1
P=tests/wid0_integrity
python3 -B "$P/damage604bw.py" "$SOURCE604AX" "$D"
python3 -B "$P/incumbent604bw.py" "$SOURCE604AX"
~~~

## Next check 604bx

Sindri, I03 / I01. For 4906350 and the paired 4904881 repair
contrast, decompose the fixed 604bw margin by training position
and scored position. Hold the words and native mask fixed.
Remove each training neighbor with normalization, then each
scored position separately. Count sign reversals. Test the same
diagnostic on the other four blocks. Reject a single-position
explanation if no deletion removes the adverse preference.

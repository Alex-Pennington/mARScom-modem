# 604db · A two-step search reaches the correct word without supplied starts

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**On 29126417/0 the shadow winner changes from 21 errors to zero
in both arms.** The known route survives actual pruning. This is
one selected synthetic word, with the search budget informed by
its known rank. Native delivery still has 21 wrong bits. No end-to-end
gain, generalization or integrity claim.

[Plan](support604da-results.md#next-check-604db) ·
[replay](prune604db.py) · [tests](test_prune604db.py).
Start with the best 32 of the 64 additions by maximum normalized
score across native offsets. Visit all 820 edits per parent. Keep
the eight highest ranked distinct strict improvements over their
respective parents. Expand once more. Compare every visited winner
against all 64 starts and the original incumbent. Larger packed
word breaks ties. Waveform and both receiver records matched the
baseline at both steps. Repeated scores matched exactly.

| Arm | Step | Unique queries including parents | Improving children | Best child errors | Best so far errors |
|---|---:|---:|---:|---:|---:|
| Native | 1 | 26,230 | 74 | 2 | 21 |
| Native | 2 | 6,562 | 6 | 0 | 0 |
| Flat | 1 | 26,067 | 73 | 2 | 21 |
| Flat | 2 | 6,488 | 5 | 0 | 0 |

The only first-step child within two errors ranked first globally
among improvements and first for parent 28 in both arms. It still
trailed the incumbent. Pruning against the incumbent would have
lost it. The correct child then ranked first. Reference bits only
grade the frozen search. This costs up to 32,800 edit visits plus
64 initial scores beyond the original 8,097 visits. No timing claim.

## Reproduce

After [604cz](score604cz-results.md#reproduce), retain B and N.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/prune604db.py" "$B" "$N"
(cd "$P" && python3 -B -m unittest test_prune604db)
~~~

## Next check 604dc

Sindri, I01 / R03. Freeze the same two steps on the other four
604cz blocks, retaining 29126415/4 as a hard negative. Challenge
the unchanged rule on disjoint 30126424 blocks 3 and 4 (exact)
and 8 (wrong). Require parity on every observer, both exact
controls retained per arm, 29126412/3 repaired, zero changed
wrong words and no new wrongs. Report all outcomes even on
failure. Keep 32126442 held out until this test passes.

# 604cx · Equal slots move the failure to the other block

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject equal interleaving as a replacement.** It supplies the
exact word for 29126412/3 on both arms, but misses the flat arm
on 29126417/0. The first useful new entry in that arm ranks 57th
in the refined list and 543rd in the pooled one. It is the budget
that excludes these entries. Both sources contain them.

[Plan](regenerate604cw-results.md#next-check-604cx) ·
[selector](split604cx.py) · [tests](test_split604cx.py).
Take 32 entries from each source, alternating and skipping shared
words. Left uses refined labels and original mask. Right uses first
labels with the union of fingers active within the block. Each source
keeps its own soft ordering. Ranks refer to the first word within
ten errors that was absent from all 1,536 original coherent entries.
The paired columns show native / flat. A dash means no hit in 64.

| −3 dB block | Refined | Pooled | Interleaved | Truth present in 64 before → after |
|---|---:|---:|---:|---|
| 29126412 / 3 | 61 / 126 | 6 / 4 | 12 / 6 | neither → both |
| 29126415 / 0 | 91 / 93 | 30 / 1 | 60 / 2 | flat → both |
| 29126415 / 4 | 75 / 417 | 888 / 436 | — / — | neither → neither |
| 29126416 / 2 | 11 / 114 | 5 / 6 | 10 / 12 | both → both |
| 29126417 / 0 | 31 / 57 | 619 / 543 | 53 / — | neither → neither |

All five +8 dB controls retained exact leaders on both arms. These
are list memberships on selected blocks. Recovery itself starts from
[original observations](../../third_party/m110-modem/src/m110d/appd_walsh.h)
plus one refined word, a different baseline. No receiver outcome
was changed. Keep the fresh challenge separate.

## Reproduce

Reuse D and C from [604cw](regenerate604cw-results.md#reproduce).

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/split604cx.py" "$D" "$C"
(cd "$P" && python3 -B -m unittest test_split604cx)
~~~

## Next check 604cy

Sindri, I01 / R03. Retain the baseline and allocate at most 64
additional proposals. Alternate the same sources while skipping
all original coherent entries and, on weak blocks, all words
already scored in the [604cn](parent604cn-results.md) native search.
Allow unused slots. Require new top-64 coverage within ten errors
on both arms of 29126412/3 and 29126417/0 before checking native
scores. Record exact membership, slot use and overlap. Keep the
high controls intact. No threshold tuning or reference selection.

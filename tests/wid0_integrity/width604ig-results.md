# 604ig · Added training paths leave the raw hit isolated

December 30 · Sindri · P0 I01 / R03 · preliminary.

**Stop widening this list.** The sole 40126412/8 success remained
the raw rescore from state 41 at rank 24. Ranks 25–48 added no
exact rescore in any view on that word. The four other words all
had additional exact paired rescorings. The test cannot establish
what happens at other widths or in new populations.

[Plan](midpoint604if-results.md#next-check-604ig) ·
[observer](width604ig.py) · [checks](test_width604ig.py).
A separate width-48 traversal verifies all 24 original labels in
each of 64 states, then rescores the 24 additional labels. Native
recovery remains at width 24. Counts in the first four columns are
exact hits on the 1,536 additional paths only. A pair requires
compensated and raw outputs to be correct on the same path.

| Seed / word | Full | Raw | Half | Paired | Paired states before → after |
|---|---:|---:|---:|---:|---|
| 40126412 / 8 | 0 | 0 | 0 | 0 | 0 → 0 |
| 40126433 / 2 | 1,013 | 1,046 | 1,062 | 951 | 64 → 64 |
| 40126433 / 5 | 85 | 54 | 69 | 35 | 19 → 32 |
| 4808118 / 3 | 467 | 1,535 | 1,529 | 467 | 64 → 64 |
| 4909261 / 4 | 400 | 635 | 609 | 319 | 62 → 64 |

All four wave hashes, normalized returns and original trace lines
matched [604if](midpoint604if-results.md) locally. Both separate
controls remain exact. Counts are dependent paths on selected
signals, with no new receiver decisions or field estimate.
Use the [604hy setup](stages604hy-results.md#reproduction).

~~~sh
python3 -B -m unittest test_width604ig test_midpoint604if
python3 -B width604ig.py
~~~

## Next check 604ih

Sindri · P0 I01 / R03. Using only stored 604ig paths, test
whether the first exact raw rescore on each word came from a
training word close to truth in transmitted bits or encoded Walsh
digits. Measure both distances and the minima across the list.
Check all nearest training neighbors by encoded digit distance
from that first successful path, including ties. Compare their
raw outputs with the successful word. Require a second exact
neighbor before treating the hit as locally supported. Contrast
both exact controls. Do not select training by truth in a receiver.

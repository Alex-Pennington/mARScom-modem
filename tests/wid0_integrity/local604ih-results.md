# 604ih · The successful raw training word itself has 17 errors

December 30 · Sindri · P0 I01 / R03 · preliminary.

**The isolated hit is not locally supported.** At 40126412/8 the
training label behind the only exact raw output differed from
truth in 17 bits and 23 encoded Walsh digits. Both nearest training
neighbors differed from that label by ten digits. Their raw
outputs had 22 and 30 errors. The nearest labels to truth itself
were nine bits away by bit distance and 16 digits by digit distance.
These minima need not describe the same word.

[Plan](width604ig-results.md#next-check-604ih) ·
[analysis](local604ih.py) · [encoder checks](test_local604ih.py).
Order the 3,072 stored paths by initial state then trellis rank.
Use the first exact raw rescore as a retrospective anchor only.
Measure training distance to truth in transmitted order and again
after cyclic convolutional encoding and interleaving. Count every
other label at the smallest positive digit distance from the anchor.
No new receiver runs or operational access to truth.

| Seed / word | State, rank | Bits to truth / min | Digits to truth / min | Neighbor distance | Exact raw neighbors | Neighbor errors |
|---|---|---|---|---:|---:|---|
| 40126412 / 8 | 41, 24 | 17 / 9 | 23 / 16 | 10 | 0/2 | 22–30 |
| 40126433 / 2 | 0, 1 | 20 / 8 | 21 / 13 | 9 | 1/2 | 0–28 |
| 40126433 / 5 | 0, 7 | 19 / 10 | 24 / 15 | 9 | 0/1 | 20 |
| 4808118 / 3 | 0, 1 | 7 / 0 | 15 / 0 | 9 | 3/3 | 0 |
| 4909261 / 4 | 0, 1 | 13 / 0 | 16 / 0 | 9 | 1/1 | 0 |

Both necessary-recovery controls have local support. At 33/5 the
first hit has none despite 100 exact raw paths overall. One local
neighborhood cannot establish global absence or general reliability.
See [604ig](width604ig-results.md) for input parity. Reproduce
from tests/wid0_integrity using its setup and NumPy.

~~~sh
python3 -B -m unittest test_local604ih
python3 -B local604ih.py
~~~

## Next check 604ii

Sindri · P0 I01 / R03. Using the five frozen state and rank
anchors, observe every single-bit training edit individually with
the same correlations. Compare compensated, midpoint and raw
outputs. No search or substitutions. Require unchanged anchors,
original labels and returns. Test whether the lone 12/8 raw hit
is destroyed by all 40 edits, unlike the two exact controls.
Count the preserved and newly shared exact outputs. Distinguish
edit sensitivity from a failure to propose nearby labels.

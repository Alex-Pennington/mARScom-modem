# 604ic · Stable training votes can undo an exact recovery

December 30 · Sindri · P0 I01 / I04 / R03 · preliminary, retrospective.

**Reject voting by frequency, even with the stability check.**
On 4909261/4 it would replace the exact native correction with a
seven-error payload word. All three views still preferred that
incorrect word in every omission. This is a hypothetical loss
on a known exact control. No receiver changed its output.

## Method and observations

[Plan](access604ib-results.md#next-check-604ic) · [analysis](modes604ic.py).
Verify 1,536 distinct training labels in [trellis order](../../third_party/m110-modem/src/m110d/appd_walsh.h)
using the leading six transmitted bits. Count the most frequent
compensated output, raw output and same-path agreement. Require
one identical unique word across all three counts on the full set
and with each start state's 24 paths removed. Ties, empty views
or disagreement mean abstain. These omissions share observations.

On 18 selected words, nine stable choices were exact, five wrong
and four abstained. Two exact and one wrong stable choices were
already stock. All counts are word-level and dependent.

| Seed / word | Stock errors | Three modal error counts | Omissions changing any mode | Stable choice errors |
|---|---:|---|---:|---:|
| 40126412 / 8 | 17 | 29, 21, 28 | 0 | — |
| 40126433 / 2 | 20 | 0, 0, 0 | 0 | 0 |
| 40126433 / 5 | 23 | 20, 20, 20 | 0 | 20 |
| 40126448 / 2 | 20 | 0, 0, 0 | 0 | 0 |
| 40126417 / 9 | 21 | 0, 0, 0 | 0 | 0 |
| 40126445 / 2 | 19 | 26, 26, 26 | 0 | 26 |
| 4808118 / 3 | 0 | 0, 0, 0 | 0 | 0 |
| 4803671 / 6 | 0 | 0, 0, 0 | 0 | 0 |
| 4909261 / 4 | 0 | 7, 7, 7 | 0 | 7 |
| 4909157 / 3 | 0 | 23, 0, 0 | 0 | — |
| 40126407 / 0 | 15 | 0, 0, 0 | 0 | 0 |
| 40126433 / 6 | 20 | 12, 12, 12 | 27 | — |
| 40126437 / 4 | 16 | 0, 0, 0 | 0 | 0 |
| 40126413 / 2 | 22 | 0, 0, 0 | 5 | — |
| 4903594 / 7 | 17 | 17, 17, 17 | 0 | 17 |
| 4908586 / 2 | 23 | 23, 23, 23 | 0 | 23 |
| 4805684 / 2 | 19 | 0, 0, 0 | 0 | 0 |
| 39126404 / 2 | 10 | 0, 0, 0 | 0 | 0 |

Both absent truths from [604hw](views604hw-results.md) receive
false confirmation. The proposed word differs from stock on
4903594 despite identical error counts. On 40126433, changes at
2 and 5 would still leave damage at 5 and 6. The mixed words
of incomplete 17, 37 and 45 would all change, violating the
fragment protection. Keep actual nonzero recovery and release
rules intact.

## Reproduction

Use [604hy setup](stages604hy-results.md#reproduction). This
analysis used only stored path observations. From a fresh checkout
in tests/wid0_integrity the script regenerates the selected traces
in a temporary directory. No population or cost estimate.

~~~sh
python3 -B -m unittest test_modes604ic
python3 -B modes604ic.py
~~~

## Next check 604id

Sindri · P0 I01 / I04 / I20. On the 14 stored words with four
score columns (604ib plus the 604hy and 604hz votes), test a
necessary condition for any later frequency proposal. Does also
requiring both gain leaders, both phase leaders or all four leaders
to agree with the stable mode remove false confirmations without
changing a fragment or a still-wrong message? Require competition
and a gap above 1e−8 within each required column. Keep exclusions
separate and report the nonzero recovery subset even if unsafe.
Do not enable any change. The four older 604hw traces lack columns.

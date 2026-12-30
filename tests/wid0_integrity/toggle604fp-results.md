# 604fp · Single selection changes cannot cover every original wrong word

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnostic

[Plan](fingers604fo-results.md#next-check-604fp) · [Observer](toggle604fp.py)
· [Domain tests](test_toggle604fp.py) · [Rescore source](train604fn.py)

**Reject universal coverage.** On 4909562 none of the 560 changes
restores word 2. Its best proposal still has 18 errors. Three
other wrong words have exact alternatives. No rule identified
those alternatives without a reference. No delivery changed.

## Stock observations

Toggle one noncentral finger at one symbol, using untouched training
and correlations. Count changes by word value, including different
words at the same distance. The two right columns count **exact
shadow words** over possible changes of each type. Dashes indicate
zero opportunities.

| Seed | Word | Stock errors | Changed / 560 | Remove | Add |
|---|---:|---:|---:|---:|---:|
| 4805682 | 2 | 24 | 99 | 0/1 | 3/559 |
| 4801671 | 6 | 8 | 26 | 0/15 | 24/545 |
| 4805360 | 9 | 0 | 0 | 47/47 | 513/513 |
| 4902120 | 2 | 0 | 0 | 43/43 | 517/517 |
| 4800329 | 2 | 23 | 106 | 1/22 | 1/538 |
| 4806492 | 2 | 0 | 0 | 20/20 | 540/540 |
| 4909562 | 2 | 24 | 55 | — | 0/560 |
| 4904729 | 2 | 0 | 0 | 12/12 | 548/548 |

The last four seeds are disjoint controls selected before replay.
All four exact words survive every toggle, including the original
4805360 word involved in the [experimental regression](anchor604fm-results.md).
This is four controls, not 2,240 independent messages. The 29
successful toggles on wrong words are dependent and selected
with truth. The scope is one word per signal. Subsequent words
and integrity gates would still have to pass in a real receiver.

The remaining 4909562 word has no selected side fingers. Its
correlation is 0.2527217. The alternate boundary wins, but the
estimated recovery delay is zero, so no recovery list runs. The
first pass has 22 errors and the refined word has 24. Keep I01
and R03 open for this case.

## Reproduction and limits

Follow the [604fm prerequisites](anchor604fm-results.md#reproduce).
From tests/wid0_integrity run

~~~sh
python3 -B -m unittest test_toggle604fp
python3 -B toggle604fp.py
~~~

To verify selection and stock bytes against the original export,
supply the two extra arguments on the first replay.

~~~sh
git grep -h -o -E '\b4[89][0-9]{5}\b' 3ce44a50 -- '*.py' '*.md' | sort -u > /tmp/seeds604fp
python3 -B toggle604fp.py "$EXPORT_DIR" /tmp/seeds604fp
~~~

All eight original outcomes matched archive and reconstructed
bytes. The copied rescore matched the original before every grid.
Both domain tests passed. One x86_64 host, two generator orders.
The [frozen selection](fingers604fo-results.md#next-check-604fp)
uses the uniformly wrong or exact archive strata, excludes 303
documented seed numbers and measures availability only. No new
candidate or ARM request.

## Next check 604fq

Sindri · P0 I01 / R03 / R05. The [604fn](train604fn-results.md)
mask comparison holds training and correlations fixed, but a
finger index is relative to the tracked position. Test whether
residual timing absorbs the nominal displacement between stock
and zero at 4805360 word 9. Trace actual sample coordinates at
entry and for all 19 differing selections, including phase offset
and residual timing. Compare first and last chip, with 4906171
as a separate word 9 control. Verify all native words and both
mask-only and joint exchange identities. Keep index effects
distinct from physical path identification. Then test 4909562
coverage under independent training and correlation controls.

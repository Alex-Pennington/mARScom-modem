# 604di · A blind delay grid separates four selected decisions

December 30, 2026 · Sindri · P0 I01 / R04 · preliminary

**Pass the fixed-pair diagnostic.** The grid favors the correct
incoming word on 4802654 and 4903793, and retains both exact native
repairs. In all four comparisons the measured delay alone still
favors the original recovery winner under the new guard. The change
on the two wrong cases comes from the delay search.

[Plan](spacing604dh-results.md#next-check-604di) ·
[scorer](blind604di.py) · [tests](test_blind604di.py).
Use the same incoming and recovery words as 604dh. For each word,
maximize the original fit over 48 signed delays (−24 through +24
excluding zero) and three timing offsets. Use a 24-sample delay
allowance in the guard for every score. The selector sees only
the score array. Generated spacing is used for comparison afterward.
Positive margins favor the recovery winner over the incoming word.

| Seed / block | Native errors before → after recovery | Maximizing delays incoming / winner | Measured margin | Known spacing | Blind margin |
|---|---:|---:|---:|---:|---:|
| 4802051 / 1 | 13 → 0 | −19 / −19 | +0.024777582 | +0.027159595 | +0.027159595 |
| 4802654 / 4 | 0 → 25 | +3 / +4 | +0.012906892 | −0.069780462 | −0.072266490 |
| 4906577 / 4 | 20 → 0 | −18 / −19 | +0.111725036 | +0.111725036 | +0.108357598 |
| 4903793 / 1 | 0 → 18 | +5 / +5 | +0.023141802 | −0.079190816 | −0.079190816 |

The maximizing delays need not identify the physical path. The
incoming word on 4802654 peaks at three samples despite five
generated. Stock archive parity, observer parity and the original
guard reconstruction passed. All four pairs were selected after
earlier diagnosis. No live decisions, delivery gain or CPU claim.
Further rival, independent control and integration tests are needed.

## Reproduce

Use the [604df](omit604df-results.md#reproduce) X and B directories.
Require exact delays and margin agreement within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/blind604di.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_blind604di test_spacing604dh)
~~~

## Next check 604dj

Sindri, I01 / R04. Freeze a disjoint [604ar](repair604ar-results.md)
challenge at digest rank four (one based) in every −5 and −3 dB
architecture × EEE / WWW cell. Skip cells without four entries.
No substitution of cases. At each stock full-payload recovery call
with changed word, select incoming only for a strictly negative blind
margin below −1e−10. Preserve ties and all other stock decisions.
Check stock parity, unchanged exact words, changed wrongs, exact
repairs and eligibility. Require at least one repair, zero exact
losses and zero changed wrongs. Count partial and marker calls
separately. Preserve 32126442. Even a pass needs end-to-end tests.

# 604dp · Native search misses all three remaining correct words

December 30, 2026 · Sindri · P0 I01 / R03 / R04 · preliminary

**Split the failures.** At 4808480/0 and 4902755/4 the exact word
beats both finalists under the blind delay score, but the native
search never visits it. At 4906657/6 it is also absent and would
lose to both wrong words. More proposals alone cannot resolve the
last comparison using this score.

[Plan](oracle604do-results.md#next-check-604dp) · [observer](visits604dp.py) · [tests](test_visits604dp.py)

| Seed / block | Unique visits | Truth rank | Nearest errors | Truth peak lag | Incoming − truth | Winner − truth |
|---|---:|---:|---:|---:|---:|---:|
| 4906657 / 6 | 8,094 | Absent | 5 | −4 | +0.002907834 | +0.006564572 |
| 4808480 / 0 | 8,094 | Absent | 3 | +4 | −0.003730483 | −0.007548860 |
| 4902755 / 4 | 8,095 | Absent | 2 | +5 | −0.017344658 | −0.034911871 |
| 4807680 / 1 | 7,168 | 15 | 0 | +4 | 0 | −0.069829466 |
| 4906657 / 8 | 8,090 | 27 | 0 | −5 | 0 | −0.006026685 |
| 4808480 / 1 | 7,276 | 3 | 0 | −7 | 0 | −0.042795500 |
| 4902755 / 3 | 8,095 | 15 | 0 | +6 | 0 | −0.027919390 |

Native ranks use the original fit, descending by score then packed
word, over distinct visits. Each call made 1,537 initial evaluations
and 8 × 820 neighbor evaluations. Repeated scores matched, the first
rank matched the native winner and all checked stock fields matched
the archive. The last two columns use the separate 48-delay blind
grid. Reference scores were measured after selection in an observer.
The four exact incoming controls matched at every lag. Both finalist
grids matched the earlier captures to 1e−12.

No claim that truth beats other untested rivals. These seven calls
on four selected signals use local x86_64 with the source draw order.
No receiver behavior change, hardware replication or gain claim.

## Reproduce

Prepare X and B through [604do](oracle604do-results.md#reproduce),
including its two new observer grids. Keep B outside Git. Require
counts and ranks exactly, displayed margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/visits604dp.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

All 258 WID 0 tests passed.

## Next check 604dq

Sindri, I01 / R03. On the same seven calls freeze the 1,537 original
starts and both 604de alternatives (refined labels, union mask) before
grading. Measure nearest Hamming distance to truth in each list
and in its top eight by native score. A radius-two expansion can
reach truth exactly when a parent lies within two bits. Require
coverage of 4808480/0 and 4902755/4 with all four controls retained
before testing selection against additional rivals. Record unreachable
cases separately. Keep 4906657/6 open for a separate scoring test
even if coverage succeeds. No automatic substitution or delivery
change. Preserve 32126442 and the protected Appendix C recoveries.

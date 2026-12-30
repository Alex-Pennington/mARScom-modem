# 604dm · Prior delay support blocks the known partial repair

December 30, 2026 · Sindri · P0 I01 / R04 · preliminary

**Pass only the retrospective check.** Of 13 stored changed words
on 11 signals, just two had a preceding changed recovery. Only one
of those two would have switched. It motivated the rule.

[Plan](message604dl-results.md#next-check-604dm) ·
[analysis](prior604dm.py) · [tests](test_prior604dm.py)

| Seed / block | Previous native peak | Blind margin | Prior magnitude margin | Result |
|---|---:|---:|---:|---|
| 4906657 / 8 | −20 | −0.006026685 | +0.007212410 | Keep native, 51 errors instead of 26 |
| 4907695 / 4 | +9 | +0.054206598 | +0.052960521 | No switch, both native repairs intact |
| 4807680 / 1 | None | −0.069829466 | N/A | Retain the proposed 13 → 0 repair |

Margins compare native minus incoming, maximizing each over either
sign at the previous native peak magnitude for the second check.
Require both available margins below −1e−10. Reset at each message.
The other eight signals have no switches. No label in the decision.
These stored comparisons cannot establish end-to-end performance.

**Residual risk.** On 4907695, all 26 stock errors lie outside the
two changed recovery words. The delay comparison cannot detect
those errors. A first-call change also has no prior check. Reject
any claim of payload integrity from this rule alone.

## Reproduce

Run [604dj](fourth604dj-results.md#reproduce) and
[604dk](short604dk-results.md#reproduce) with the same X and B.
Match counts exactly and margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/prior604dm.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

252 tests passed on local x86_64.

## Next check 604dn

Sindri, I01 / R04. Integrate prior support in the temporary 604dl
receiver. Check 4807680 and 4906657 as positive and negative controls.
From the same cells beyond rank four excluding 604dk, freeze short
multiple-change cases 4808480 and 4902755, longer multiple-change
cases 4807557 and 4901004 and exact controls 4807535 and 4807527.
These six are disjoint from the preceding delay tests. Check every
actual change including marker calls. Require the known controls,
a disjoint full repair and independent exposure of prior support,
no changed wrongs, new wrongs, losses or endpoint changes. Check
waveform, archive stock and flat parity. No substitutions or tuning.

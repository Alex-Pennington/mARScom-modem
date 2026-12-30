# 604av · All three timing offsets prefer two incorrect replacements

December 30 · Sindri · P0 I01 / I04 · Preliminary [frozen challenge](timing604au-results.md#next-check-604av).
**Reject prediction unanimity alone.** Of five damaged words it
would repair three and change two to other wrong words. Only two
of four damaged messages would then have every word correct. Neither
arm was modified. No delivery gain or regression in this test.

| Third-ranked seed / block | Errors stock → shadow | Fit advantage over stock | Minimum prediction advantage over stock |
|---|---:|---:|---:|
| 4802302 / 4 | 23 → 13 | −0.011926 | +0.013098 |
| 4802302 / 9 | 20 → 0 | −0.009394 | +0.031849 |
| 4803156 / 1 | 23 → 0 | +0.026685 | +0.023339 |
| 4904881 / 0 | 6 → 0 | +0.021313 | +0.030512 |
| 4905275 / 1 | 23 → 14 | −0.005757 | +0.032425 |

Even the smallest offset advantage on 4905275 exceeds the
corresponding margin for the exact 4904881 repair. A higher
minimum alone cannot retain all repairs and remove both mistakes.
Fit alone would retain the two single-word repairs and exclude
both wrong substitutions, also dropping the repair at 4802302 / 9.
Requiring fit agreement gives the same result here, post hoc.

[Driver](challenge604av.py) verifies both builds and all 20 normalized
arms on x86_64. The eight cases are disjoint from ranks one and two
in these cells. Ten payload calls, plus one excluded marker on
4905275. No switch on exact seeds 4802772, 4801533, 4900036, 4903479
or the other exact word at 4904881 / 10. The two separate adverse
controls 4802051 and 4906577 retained all five exact words. Duplicate
proposals counted once. These selected strata do not estimate rates.

After [604au setup](timing604au-results.md), reuse its observer.
Require exact outcomes, margins within 0.000001.

~~~sh
python3 -B "$PYTHONPATH/challenge604av.py" "$PWD/wid0-exports" timing604au/probe
python3 -B -m unittest test_challenge604av
~~~

## Next check 604aw

Sindri, I01 / I04. Integrate only in scratch. At each stock recovery
including marker calls, require a distinct alternative to beat all
other distinct choices strictly on fit and each prediction. No access
to payload truth, position or seed. Keep endpoint and all earlier
gates. Require both selected repairs 4803156 and 4904881, unchanged
wrong bytes 4802302 and 4905275, preserve exact 4802051, 4906577 and
4806902. Stop on any failed requirement. Then use the first 12 seeds
from 30128300 with stream 13 payload length divisible by five and at
least 35 bytes. Cycle templates 4803156, 4904881, 4802302, 4905275 twice,
then the same four with +8 dB dual on the first two and null on the
last two. Alternate order 02 / 20. Require unchanged endpoints,
no exact loss, new wrong, changed wrong delivery or null detection,
both strong exact and at least one fresh exact gain. No extension
on zero exposure. Track resource cost separately.

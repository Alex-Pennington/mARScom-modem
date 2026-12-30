# 604ak · One interval drives the harmful prediction preference

December 30 · Sindri · P0 I01 / R04 · Preliminary [frozen test](held604aj-results.md#next-check-604ak).
The [observer](quarters604ak.py) holds candidates and all fitted
gains fixed. Group residual energy by the ten-symbol interval being
predicted. Subtract each alternative's normalized error from native
error. Check the four terms against the [604aj](held604aj.py)
prediction margin to absolute 1e−12. Positive favors the alternative.

| Seed / block · alternative | 0–9 | 10–19 | 20–29 | 30–39 | Minimum after one omission |
|---|---:|---:|---:|---:|---:|
| 29126416 / 2 · fit rival | +0.005290326 | −0.003420655 | +0.007080520 | −0.002375292 | −0.000505622 |
| 29126416 / 2 · truth | +0.000364624 | −0.001546998 | +0.005819823 | −0.001737747 | −0.002920121 |
| 29126415 / 0 · fit rival = truth | +0.017666481 | +0.007632256 | +0.002707868 | +0.006746611 | +0.017086735 |
| 4804272 at 1 ms / 0 · fit rival | +0.000855058 | −0.004198887 | +0.000920085 | +0.004792517 | −0.002423744 |
| 4804272 at 1 ms / 0 · truth | +0.014117622 | +0.006037632 | −0.002057883 | +0.004792517 | +0.008772265 |

Both arms match. Only omitting symbols 20–29 flips the 20-error
rival on 29126416. It also flips truth. The strict correct choice
on 29126415 survives all omissions but leaves block 4 wrong. On
the 1 ms input only the final omission flips the fit rival, while
truth survives every omission. The four views reuse observations
and training neighborhoods. These are sensitivity checks.

Retain worst omission as a diagnostic, with no receiver change.
Three selected comparisons cannot establish false-choice risk.
Use [604ad setup](shared604ad-results.md), require exact counts and
absolute tolerance 0.000001 on the displayed differences.

~~~sh
python3 -B tests/wid0_integrity/quarters604ak.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_quarters604ak)
~~~

## Next check 604al

Rank all 1,536 coherent words by their minimum prediction margin
over the four omissions against the native winner. Include native
at zero and require a strictly positive margin to switch. Resolve
candidate ties by larger packed word. Keep stock and flat separate.
Require no changed wrong on 29126416, correct block on 29126415
and the 1 ms case, and no lost exact word on two disjoint
[603bf](exposed603bf-results.md) stock recovery controls 4810230
block 5 and 4900787 block 1. Require original output parity.
No substitution. Count the number beating native, not only the
selected result. Any failed condition rejects this selection rule.

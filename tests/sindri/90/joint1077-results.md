# 1077 · Rolling decisions combine bits from incompatible winning paths

December 29 · Sindri · P0 I22 Playback · Preliminary [joint test](lag1076-results.md#next-check-1077).
The [driver](joint1077.py) tracks all four bit pairs in chronological
order and checks both marginal minima against separate forced-bit
histories through step 2339. Costs below are excess above the minimum
at step 671, on projection 01 of 10500102.

| Strength | 00 | 01 | 10 | 11 | Best pairs at 670, 671, 672 |
|---|---:|---:|---:|---:|---|
| 5/8 | 0 | 548 | 302 | 18 | 00, 00, 00 |
| 6/8 | 2 | 530 | 304 | 0 | 00, 11, 00 |
| 8/8 | 10 | 530 | 312 | 0 | 00, 11, 00 |

No ties. On 6/8 and intact 8/8 the rolling pair is 01 at lag 34
and 10 at 35. Neither mixed pair wins any of these three steps.
At the end the winning pair is 00, with 01 and 10 respectively
614 and 302 above minimum at 6/8 and 596 and 302 above at 8/8.
Control 03 prefers 00 throughout the three steps and at the end
on all three inputs. One strict transient decision explains the
shifted error. A coherent pair alone does not make the remaining
payload correct. No receiver change.

After [1050 setup](fresh1050-results.md#reproduction), require exact
costs. The unit test exhaustively checks short paths including ties.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/joint1077.py "$D/cache1050"
(cd tests/sindri/90 && python3 -B -m unittest test_joint1077)
~~~

## Next check 1078

Check disjoint saved 10500101 native and 10690101 and 10690102
noise and intact traces. Across all 14 projections count adjacent
bit pairs whose best prefix switches both bits and immediately
returns around lag 34. Verify every event against the rolling and
terminal paths, comparing intact controls separately. Do not infer
prevalence or change delivery.

# 604be · Blind rivals exclude static raw energy on three targets only

December 30 · Sindri · P0 I01 / I04 · Preliminary [exact check](expand604bd-results.md#next-check-604be).
All three discovery targets have a strict positive lower bound
without any reference-derived rivals. Across five separate −3 dB
blocks, truth is absent from all five lists but none supplies that
bound. All five paired +8 dB words are present. **Keep the exclusion
specific to the three discovery blocks.** List omission alone does
not establish a scoring obstruction.

| Discovery or control / block | Truth present | Wrong words | Lower bound (%) |
|---|---|---:|---:|
| 4803830 / 9 | No | 2048 | +1.799749 |
| 4802302 / 4 | No | 2048 | +2.709939 |
| 4905275 / 1 | No | 2048 | +0.864599 |
| 4803156 / 1 | No | 2173 | −5.759686 |
| 4904881 / 0 | Yes | 2173 | −5.555032 |
| 4906350 / 9 | Yes | 2157 | −12.814673 |

| Separate native seed / block | Wrong words −3 / +8 dB | Lower bound (%) −3 / +8 dB |
|---|---:|---:|
| 29126412 / 3 | 2175 / 2038 | −0.526774 / −13.110927 |
| 29126415 / 0 | 2176 / 2031 | −2.719691 / −13.248353 |
| 29126415 / 4 | 2173 / 2095 | −3.933004 / −13.613443 |
| 29126416 / 2 | 2176 / 2034 | −3.778972 / −17.091398 |
| 29126417 / 0 | 2176 / 2084 | −0.317659 / −11.305715 |

The [checker](exact604be.py) uses 604bd blind lists only, with two
paths per start per mask. A numerical solver proposes a mixture of
rivals. The checker independently encodes its words and truth,
converts the stored real and imaginary parts to integers on one
binary scale, and squares and sums exactly. It compares the
count-weighted mean to truth per finger as rational numbers.
The minimum relative advantage is the reported lower bound.
For any nonzero nonnegative static weighting, a positive minimum
forces some rival to beat truth. For all rows the numerical upper
bound on this finite set differs by less than 0.00001 percentage
point. Negative results leave unlisted rivals unresolved.

Four separate seeds, two blocks from 29126415. All signals previously
observed. Exact arithmetic applies to stored binary64 samples, not
independent hardware or unrounded waveforms. No decoder change.

Use [604ax](source604ax-results.md) and [604ao](labels604ao-results.md)
captures outside Git and SciPy 1.17.0. From the repo root with each
directory variable pointing at its capture, require exact counts and
signs, bounds within 0.001 percentage point.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/exact604be.py "$SOURCE604AX" "$LABELS604AO"
(cd tests/wid0_integrity && python3 -B -m unittest test_exact604be)
~~~

## Next check 604bf

Sindri, I01. Test whether phase relationships can escape this
obstruction. For each rival and truth, sum the real correlation
products between distinct symbols at lags 1 to 8 with weight
9 minus lag, separately per finger. Compare a common nonnegative
combination of these terms and raw energies against the same blind
rivals. Require a strictly favorable common margin on all three
discovery blocks and check controls separately. A positive lower
bound against truth rejects the family for that comparison. Never
apply truth-fitted weights in a receiver.

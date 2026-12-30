# 604fs · Both correlation frames favor the same three-bit error

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary

[Plan](options604fr-results.md#next-check-604fs) · [Identity check](shared604fs.py)
· [Tests](test_shared604fs.py)

**Reject same-label agreement as a selector.** On 4909562, 518
training labels give the identical three-bit wrong word in both
frames. Only 216 give the correct word in both. The truth is
second. The stock delivery remains unchanged with 24 errors at
this word. Reducing that distance to three would still fail
message integrity.

## Four selected word 2 comparisons

Count a vote only if the two complete 40-bit outputs from the
same training label agree. Each row has 1,536 labels.

| Seed | Agree | Distinct agreed words | Truth votes | Strongest wrong | Truth rank |
|---|---:|---:|---:|---:|---:|
| 4800329 | 1,051 | 85 | 535 | 183 | 1 |
| 4909562 | 1,196 | 91 | 216 | 518 | 2 |
| 4806492 | 1,536 | 1 | 1,536 | 0 | 1 |
| 4904729 | 1,536 | 1 | 1,536 | 0 | 1 |

On both affected inputs the leading wrong word is identical
across the native, flat and agreement counts. On 4800329 it
has 16 wrong bits and appears 258, 206 and 183 times. On
4909562 those counts are 603, 552 and 518. Both frames share
observations and training. Agreement is correlated evidence.
The counts do not measure odds of a safe delivery.

## Reproduce

Follow the [604fr prerequisites](options604fr-results.md#reproduction).
The same optional export arguments apply.

~~~sh
python3 -B -m unittest test_shared604fs
python3 -B shared604fs.py
~~~

All four tests passed. The identity check reproduced all 604fr
marginals, original archived bytes and endpoints. It compares
words directly before reducing them to counts and bit errors.
Same selected inputs, no new signals or receiver decisions claimed.

## Next check 604ft

Sindri · P0 I01 / R03. Compare the truth and leading shared
wrong word by fitting complex gains on other symbols. Hold
out symbol indices modulo four, using the native selected
correlations, the original ±8 triangular window and no
same-fold gain observations. Sum 2 Re(observation × conjugate
gain) minus squared gain magnitude on held-out positions.
Require a strictly positive truth margin on both affected
words and on 4806492 and 4904729 against the same three-bit
error pattern. Report each fold. Check encoding against the
original training digits. Proposals still depend on all samples,
so this tests a scoring mechanism only. No delivery changes.

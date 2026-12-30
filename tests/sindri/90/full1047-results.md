# 1047 · The cropped comparison omitted almost all of a one-bit difference

December 29 · Sindri · P0 I22 · Playback · Preliminary.
[Plan](expand1046-results.md#next-diagnostic-1047) · [driver](full1047.py).
On 9400101 the noise interval captured 0.9999999898 of the first
one-bit rival's difference energy but only 1.0393 × 10⁻⁹ of the
second's. Restricting the comparison to that interval left almost
no signal for the disputed pair. With the entire PCM and no timing
or gain fit, the positive quarter-sample input prefers the exact
word on both sides by 0.001262 and 0.010727 in cosine similarity.

On the six prior seeds, each timing picked the correct word from
the pooled rolling and terminal list (18/18 selections including
nine previously exact). No cutoff ties. One prior abstention resolved.
These timings reuse the same noisy recordings and candidate lists.
This is a conditional ranking diagnostic only.

## Disjoint check

Use the four archived [1003](fresh1003-results.md) inputs as separate
controls with one timing each. Deduplicate rolling and three cheapest
terminal words. Count any third/fourth tie as unresolved, even where
the selected representative is exact.

| Seed | Condition | Errors in list | Outcome |
|---|---|---|---|
| 10030101 | Intact | 0, 1, 1 | Cutoff tie |
| 10030102 | Intact | 0, 1, 2 | Cutoff tie |
| 10030101 | Noise | 25, 25, 24, 22 | 24 errors |
| 10030102 | Noise | 14, 26, 8, 0 | Exact |

**Reject the reliability claim.** On 10030101 noise the correct
payload was absent and both halves preferred a wrong word to all
rivals. No production change, delivery credit or candidate submission.
The held lists use one timing, so this does not decide whether the
full three-timing construction would supply the missing word.

## Reproduction

Use the caches from [1046](expand1046-results.md) and [1003](fresh1003-results.md).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/full1047.py "$D" "$QUARTER" "$HELD" "$FRESH"
```

Require unchanged input hashes, winner indices as in 1046 except
9400101 positive now 0, the table above, and fractions within 1e−10.
Next collect only the missing ±0.25 timings on the 1003 noisy signals.
Freeze the 1046 pooled list and full PCM scorer. Count omissions,
cutoff ties, wrong winners and original exact controls separately.
No claim from an intact tie or an oracle-inserted word.

# 604ft · The gain score beats one wrong word and loses to another

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary scoring study

[Plan](shared604fs-results.md#next-check-604ft) · [Observer](held604ft.py)
· [Tests](test_held604ft.py) · [Paired counts](shared604fs-results.md)

**Reject the gain score as a standalone selector.** On 4909562
the correct word beats the three-bit error in every fold, yet
a different shared word scores higher. On 4800329 even the
predeclared pair comparison fails. Both exact controls favor
truth over the imposed three-bit error. The receiver is unchanged.

## Test against the recurring wrong word

Each margin is the sum of scores for truth minus the rival, in
correlation energy units. Compare signs within rows. Input gains
differ. The first two rivals are the most frequent shared wrong
words. For controls, impose the same bitwise difference as the
three-bit error on 4909562.

| Seed | Rival distance | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Total |
|---|---:|---:|---:|---:|---:|---:|
| 4909562 | 3 | +182.17 | +73.95 | +343.24 | +185.16 | +784.52 |
| 4800329 | 16 | −65.51 | +6.97 | +77.01 | −121.33 | −102.85 |
| 4806492 | 3 | +2,263.47 | +400.44 | +2,608.62 | +2,506.96 | +7,779.49 |
| 4904729 | 3 | +2,077.30 | +3,153.95 | +4,936.37 | +1,852.60 | +12,020.23 |

For symbol i, retain the stock selection and phase-referenced
correlations. Use each proposed codeword to select the correlation
for each training symbol. For each finger form a weighted complex
mean g over j within eight symbols, excluding every j congruent
to i modulo four. Weights are 9 minus the absolute distance.
For the proposed digit's observation z at i, sum
`2 Re(z × conjugate(g)) − |g|²` over selected fingers.
Verify the encoder against all 40 original training digits.
Exactly three of four total margins are positive. The frozen
test requires four.

## Additional comparison over the complete agreement sets

| Seed | Shared words | Truth rank by agreement | Truth rank by gain score | Truth minus best wrong score |
|---|---:|---:|---:|---:|
| 4909562 | 91 | 2 | 2 | −76.47 |
| 4800329 | 85 | 1 | 5 | −142.19 |
| 4806492 | 1 | 1 | 1 | No shared rival |
| 4904729 | 1 | 1 | 1 | No shared rival |

No score tie with truth within 1e−9. On 4909562 only one rival
beats truth on each measure and they are different. Thus exactly
three words are undominated on those two measures. On 4800329
the truth has the unique most votes and four rivals beat its
gain score. Its undominated set contains between two and five
words. Both sets contain truth, but neither comparison identifies
it uniquely. Controls with a single proposal give no ranking test.

## Limits and reproduction

The gain fit excludes the scored fold. Proposal generation,
tracking and path selection still share observations across folds.
The four folds are dependent. These inputs have been examined
since 604fp. The expanded ranking check is exploratory. There is
no blind receiver gain, release change or candidate for ARM64.

From tests/wid0_integrity use the [604fm dependencies](anchor604fm-results.md#reproduce)
and the same optional verification arguments as [604fp](toggle604fp-results.md#reproduction-and-limits).

~~~sh
python3 -B held604ft.py
python3 -B -m unittest discover -p 'test_*.py'
~~~

Matched the four archived outcomes, training multiplicities and
native decisions. All 371 tests passed. Compare the reported margins to 0.02 absolute
tolerance and require the same ranks and integer counts.

## Next check 604fu

Sindri · P0 I01 / R03. Test the coverage of the undominated set
before trying a combined selector. Compare distinct shared words
on agreement count and four-fold gain score. Discard a word only
if a competitor is at least as good on both and strictly better
on one. Keep ties. Check all counts on 4909562 and 4800329 and
test one additional wrong and exact word 2 per generator order
under the 604fp criteria using the 604fu-<seed> hash and a new
exclusion list. Require original bytes, complete proposal lists
and the correct word in every set. Report absent proposals,
dominated truths, ambiguous sets and wrong singletons separately.
No truth-based selection, delivery or threshold change.

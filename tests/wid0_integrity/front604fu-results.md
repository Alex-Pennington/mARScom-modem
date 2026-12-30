# 604fu · Requiring agreement loses the correct word before ranking

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary list diagnostic

[Frozen test](held604ft-results.md#next-check-604fu) ·
[Probe](front604fu.py) · [Tests](test_front604fu.py)

**Reject coverage on 4808152.** With native phase compensation,
two of 1,536 training labels produce the correct word. Without
that compensation, the closest proposal is five bits away.
No pair agrees on the truth. Changing how the 88 shared words
are ranked cannot fix this failure.

## Six word 2 comparisons

Count the training labels for which both frames produce the same
40-bit output. Give each distinct shared word its [four-fold gain
score](held604ft-results.md). Keep a word unless another is at
least as good on both measures and strictly better on one. Keep
ties. The last column compares the resulting set to the reference.

| Seed | Stock word errors | Agreements | Distinct | Truth votes | Truth ranks by count / gain | Kept | Result |
|---|---:|---:|---:|---:|---|---:|---|
| 4800329 | 23 | 1,051 | 85 | 535 | 1 / 5 | 4 | Ambiguous with truth |
| 4909562 | 24 | 1,196 | 91 | 216 | 2 / 2 | 3 | Ambiguous with truth |
| 4808152 | 23 | 861 | 88 | 0 | Absent | 5 | Ambiguous without truth |
| 4802150 | 0 | 1,536 | 1 | 1,536 | 1 / 1 | 1 | Exact |
| 4902794 | 16 | 1,006 | 46 | 560 | 1 / 1 | 1 | Exact |
| 4905700 | 0 | 1,536 | 1 | 1,536 | 1 / 1 | 1 | Exact |

The first two are known failures with reproduced counts. The
last four were disjoint from 307 documented seed numbers. Of
these four, one correct word is absent before ranking, none
is removed by dominance, three are exact singletons, one set
is ambiguous and there are no wrong singletons. On 4808152
the closest survivor is 11 bits wrong. The two exact controls
have no shared rival. A unique correct proposal on 4902794
is an observation at a known word position. No message was
replaced or delivered by this test.

## Reproduction

In tests/wid0_integrity on Linux x86_64, Python 3.12 with
NumPy and SciPy, g++ 14 as in [604fm](anchor604fm-results.md#reproduce).

~~~sh
python3 -B -m unittest test_front604fu test_held604ft test_shared604fs test_options604fr
python3 -B front604fu.py
~~~

Optional verification against the [checked export](lineage603-results.md)
uses the historical exclusion list. Use this invocation in place of
the last command when the export is available.

~~~sh
git grep -h -o -E '\b4[89][0-9]{5}\b' 705f338 -- '*.py' '*.md' | sort -u > /tmp/seeds604fu
python3 -B front604fu.py "$EXPORT_DIR" /tmp/seeds604fu
~~~

All six archived stock outcomes and reconstructed bytes matched.
Checked 1,536 unique training labels for each word, verified
original training digits and compared the score sweep with an
independent direct dominance test. All 12 targeted tests passed.
The [604fp selection](fingers604fo-results.md#next-check-604fp)
uses the new hash prefix 604fu. The cases are selected on stock
outcome. Training labels and folds share evidence. Neither set
size nor agreement count is a field accuracy estimate.

## Next check 604fv

Sindri · P0 I01 / R03. Use all six saved observations. Include
the union of distinct native and flat outputs, summing their
two counts per word and keeping the same gain scores. Trace
where 4808152 truth goes and count new or removed rivals on the
other five. Require truth in every undominated set, no incorrect
singleton and no new ambiguity on the three singletons. Check
native and flat lists separately as controls. Do not select
with truth or change the receiver.

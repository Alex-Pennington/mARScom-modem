# 604hj · Earlier words rule out a common recurrence cutoff

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](source604hi-results.md#next-check-604hj) · [Analysis](earlier604hj.py)
· [Tests](test_earlier604hj.py)

**Reject the apparent separation in 604hi.** At least 12 paired
recurrences retain 21 of 24 correct word and source combinations
but also 7 of 18 wrong combinations. The largest wrong count
exceeds the smallest correct count at all three ranks. Each
eligible word is used three times. These counts describe ten
previously observed signals and cannot estimate delivery rates.

## Earlier panel only

Use the original [604fy observations](frames604fy-results.md).
For each input select the correct shared word if present and the
most frequent shared wrong word if present, breaking ties by
lexical order. All present selections had at least four votes.
Apply [604hi source ranks](source604hi-results.md) and count
the 40 training edits for which both views strictly retain that
word. No path ties within 1e−8.

| Input | Correct votes | Correct paired counts | Wrong bits | Wrong votes | Wrong paired counts |
|---|---:|---|---:|---:|---|
| 4808152 | 0 | Absent | 23 | 242 | 4, 4, 4 |
| 4902794 | 560 | 12, 14, 29 | 16 | 194 | 21, 17, 19 |
| 4808102 | 113 | 22, 11, 15 | 23 | 660 | 33, 10, 15 |
| 4801966 | 0 | Absent | 26 | 266 | 7, 5, 13 |
| 4808288 | 1536 | 40, 40, 40 | — | 0 | Absent |
| 4807806 | 1536 | 40, 40, 40 | — | 0 | Absent |
| 4904698 | 1016 | 31, 27, 21 | 22 | 94 | 4, 12, 7 |
| 4904735 | 82 | 15, 7, 6 | 23 | 350 | 7, 6, 7 |
| 4909725 | 1536 | 40, 40, 40 | — | 0 | Absent |
| 4909277 | 1536 | 40, 40, 40 | — | 0 | Absent |

Correct minima are 12, 7 and 6. Wrong maxima are 33, 17 and
19. Across ranks the minimum correct minus maximum wrong is
−27. On 4808102 alone, the third source rank ties at 15 even
though both words have strict path wins on their respective edits.

## Stronger check using the same counts

The 16-bit error on 4902794 has more paired recurrences at
**every** rank than the correct word on 4904735. Its 194 votes
also exceed 82. Any common decision based only on these four
counts that cannot change acceptance to rejection as any count
increases must accept that error if it keeps this correct word.
This comparison uses different signals. It leaves within-signal
ranking open, and cannot create a proposal for either missing
reference. No receiver or production setting changed.

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction).
The analysis reused the ten saved observations. Require exact
counts, including absence and tie checks. All 23 targeted checks
passed. All 490 tests in the integrity directory also passed.

~~~sh
python3 -B -m unittest test_earlier604hj test_source604hi test_challenge604hh test_recur604hg test_expand604hf test_training604he test_margin604go test_teacher604gd test_spectral604hd
python3 -B earlier604hj.py
python3 -B -m unittest discover -p 'test_*.py'
~~~

## Next check 604hk

Sindri · P0 I01 / R03. Test within-signal ranking on the four
604hj inputs with both classes. Keep the original correct and
modal wrong comparisons. Add the highest fold-excluded gain
wrong word in each view among shared words with at least four
votes. Deduplicate full words and reuse existing counts. Test
whether any one nonnegative weighting of the three recurrence
counts, summing to one, strictly favors the correct word on
every comparison. Require a verified positive minimum margin
or certify the upper bound using rival weights. Report ties
within 1e−8 and omissions. Keep missing coverage separate.

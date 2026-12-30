# 604fy · The correct word never enters either list on 4801966

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](bounds604fx-results.md#next-check-604fy) · [Paired probe](frames604fy.py)
· [Checks](test_frames604fy.py)

**Reject gain scaling as a way to retain every correct word.**
At word index 2 of 4801966, all 1,536 training paths missed the
truth by at least six bits. The nearest rescored word in either
frame was 14 bits away. The native-only count and score left
one wrong answer at both scales. Flat and union each left two
wrong answers. No change of score on this union can recover
the word. These are diagnostic lists. No output was replaced.

## Fresh controls

Eight cases at −5 dB, stratified by stock outcome and draw order.
For each row, rank the same union twice using native and flat
correlations respectively. Keep words undominated on summed
occurrences and the [gain score](bounds604fx-results.md).
Counts below are occurrences of the correct word before filtering.
Sizes give the number of surviving words at full → half gain.

| Seed | Stock | Native | Flat | Union distinct | Native sizes | Flat sizes | Truth at both scales |
|---|---|---:|---:|---:|---:|---:|---|
| 4808102 | Wrong | 119 | 160 | 86 | 2 → 2 | 2 → 2 | Kept |
| 4801966 | Wrong | 0 | 0 | 47 | 2 → 2 | 2 → 2 | Absent |
| 4808288 | Exact | 1,536 | 1,536 | 1 | 1 → 1 | 1 → 1 | Unique |
| 4807806 | Exact | 1,536 | 1,536 | 1 | 1 → 1 | 1 → 1 | Unique |
| 4904698 | Wrong | 1,027 | 1,354 | 38 | 1 → 1 | 1 → 1 | Unique |
| 4904735 | Wrong | 86 | 135 | 112 | 5 → 3 | 5 → 3 | Kept |
| 4909725 | Exact | 1,536 | 1,536 | 1 | 1 → 1 | 1 → 1 | Unique |
| 4909277 | Exact | 1,536 | 1,536 | 1 | 1 → 1 | 1 → 1 | Unique |

Each union retained truth on 7/8, with 5/8 unique, zero wrong
singletons and zero lost unique truths. The same figures hold
for each list scored in its own frame except that native alone
had one wrong singleton. All four stock exact controls stayed
unique. For 4904698 the original training word rescored with
flat phase gave zero word errors versus 22 with native phase.
This is a word-level observation and gives no message gain.
On 4904735 half gain improved the true score rank from two to
one but left three survivors. These eight selected observations
cannot establish a delivery rate or generalize to other SNRs.

## Two diagnostic repeats with new instrumentation

For 4808152, flat alone still lacked truth. The native list had
two occurrences. At full gain both union scores placed truth
second, dominated by one rival. Native scoring left five words
and flat scoring left four. At half gain both ranked truth first
on score but kept six words. For 4902794 both lists and both
unions returned only truth at both scales. This addresses the
[native-only limitation](union604fv-results.md#december-30-clarification).
The two frames share observations. Scores and occurrences share
evidence as well.

## Reproduction

Use the [604fu environment](front604fu-results.md) in
tests/wid0_integrity. Without an export the embedded panel runs
the same reconstruction. Use just one of the two replay forms.

~~~sh
python3 -B -m unittest test_frames604fy test_bounds604fx test_front604fu test_union604fv test_terms604fw
python3 -B frames604fy.py
~~~

To check selection and stock bytes against the [export](lineage603-results.md)
use the following instead of the last command.

~~~sh
git grep -h -o -E '\b4[89][0-9]{5}\b' 8f1ffa0 -- '*.py' '*.md' | sort -u > /tmp/seeds604fy
python3 -B frames604fy.py "$EXPORT_DIR" /tmp/seeds604fy
~~~

The check excluded 311 documented seed numbers. It matched
stock bytes and endpoints on 10/10 and verified all training
labels, masks, per-symbol unit rotations and full-scale scores.
For the two repeated diagnostic cases, native correlations,
masks and option triples matched the saved 604fu observations
exactly. All 15 targeted tests passed. No ARM candidate.

## Next check 604fz

Sindri · P0 I01 / R03. On the same ten observations, score
the reference word for diagnosis only. Compare it separately
with the union, the original 1,536 training labels and its 40
single-bit neighbours, excluding the reference itself. Freeze
both frames and both scales. For 4801966 ask whether truth
strictly beats every rival in each pool. Report any violations
on all other cases. Distinguish a missing proposal from a score
failure. No reference in a blind list, no tuning and no output.

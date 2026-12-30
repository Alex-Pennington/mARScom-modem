# 604gf · Direct symbol ranking loses one previously correct comparison

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](symbols604ge-results.md#next-check-604gf) · [Comparison](pool604gf.py)
· [Tests](test_pool604gf.py)

**Reject direct scoring as a replacement on this panel.** At
flat training index 1152 on 4904698, truth leads by 31.737 on
the bit metric but trails by 213.110 on the direct metric, with
three rivals ahead. The same index is the only one of four to
rank truth first on 4808152 under the direct metric. No output
changed. The loss concerns diagnostic word ranking only.

## Four fixed training choices per input

At indices 0, 384, 768 and 1152 in the original enumeration,
freeze the gain fit and compare the [two metrics](symbols604ge-results.md)
against every distinct training word and every distinct native
or flat output. Count strict first places of the correct word.
The same inputs, proposals and choices are paired throughout.

| Seed | Pool size | Native bit → direct | Flat bit → direct |
|---|---:|---:|---:|
| 4808152 | 1,706 | 0 → 1 | 0 → 1 |
| 4902794 | 1,645 | 1 → 1 | 1 → 1 |
| 4808102 | 1,609 | 0 → 4 | 0 → 4 |
| 4801966 | 1,577 | 0 → 0 | 0 → 0 |
| 4808288 | 1,536 | 4 → 4 | 4 → 4 |
| 4807806 | 1,536 | 4 → 4 | 4 → 4 |
| 4904698 | 1,574 | 1 → 1 | 3 → 2 |
| 4904735 | 1,645 | 0 → 3 | 0 → 3 |
| 4909725 | 1,536 | 4 → 4 | 4 → 4 |
| 4909277 | 1,536 | 4 → 4 | 4 → 4 |
| Total | | 18 → 26 | 20 → 27 |

By paired identity native gains eight strict first places and
loses zero. Flat gains eight and loses one. No tie with truth
at the four fixed indices. Each frame has 40 comparisons on
ten selected signals, including two prior diagnostics. These
are repeated measures, not independent samples. They establish
no payload gain, candidate or receiver setting.

All 80 bit winners matched the original C++ option outputs and
scored at the maximum. The reference was appended for grading
only when missing from the pool, solely on 4801966. It cannot
be selected there. On 4808152, direct margins at index 1152
are +99.844 native and +26.822 flat. The other three indices
all fail. No index was chosen after scoring.

## Separate exact training

With truth supplied for training, direct scoring beats every
stored rival on 4808152 and 4808102, while the bit metric has
3 / 7 rivals ahead on 4808152 and 5 / 3 on 4808102 in native /
flat order. On 4801966, even exact training leaves 7 / 10
direct and 63 / 69 bit rivals ahead of the absent reference.
The remaining seven have no rival ahead on either score.
These are diagnostic upper comparisons on a finite pool.
They do not bound all possible 40-bit paths.

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction) and optional
export checks. This run reused the ten stored inputs. Require
exact counts, identity checks and displayed margins within 0.001.
After seed, frame and index (None denotes reference training),
the program prints original membership and pool size, then
number ahead, ties and margin for direct and bit respectively,
then membership of the bit output.

~~~sh
python3 -B -m unittest discover -p 'test_*.py'
python3 -B pool604gf.py
~~~

## Next check 604gg

Sindri · P0 I01 / R03. Check whether any common convex combination
of the direct score and half the bit score preserves all prior
strict bit wins and ranks truth first against every stored rival
on both 4808152 and 4808102 at index 1152 in both frames. Use
the same ten records. Verify necessary lower and upper bounds
against the actual limiting words. This is a feasibility test
after a loss, with no tuning or delivery. Keep the missing
4801966 proposal open separately.

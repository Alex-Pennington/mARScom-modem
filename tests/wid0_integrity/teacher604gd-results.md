# 604gd · Perfect training still produces 25 wrong bits on 4801966

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](quarters604gc-results.md#next-check-604gd) · [Replay](teacher604gd.py)
· [Tests](test_teacher604gd.py) · [Stock pass](../../third_party/m110-modem/src/m110d/appd_walsh.h)

**Reject first-pass training errors as a sufficient explanation.**
Even using the exact training word on 4801966 produces 25 bit
errors out of 40 in both frames. Every one-bit variant also
fails, with at least seven errors. The nearest listed training
word, six bits away, produces 25 errors in each frame. Equal
error counts do not imply identical decoded words.

## Paired second-pass observations

All results concern word index 2. Each pair is native / flat.
The last column counts how many of 40 possible single-bit
changes to the correct training word produce an exact output.
No transmitted word is used to make an operational decision.

| Seed | Stock message | Nearest training errors | Errors after nearest | Errors after exact | Exact from 40 edits |
|---|---|---:|---|---|---|
| 4808152 | Wrong, diagnostic | 6 | 22 / 24 | 22 / 23 | 1 / 0 |
| 4902794 | Wrong, diagnostic | 8 | 0 / 0 | 0 / 0 | 39 / 40 |
| 4808102 | Wrong | 0 | 26 / 26 | 26 / 26 | 6 / 7 |
| 4801966 | Wrong | 6 | 25 / 25 | 25 / 25 | 0 / 0 |
| 4808288 | Exact | 0 | 0 / 0 | 0 / 0 | 40 / 40 |
| 4807806 | Exact | 0 | 0 / 0 | 0 / 0 | 40 / 40 |
| 4904698 | Wrong | 5 | 0 / 0 | 0 / 0 | 40 / 40 |
| 4904735 | Wrong | 0 | 0 / 0 | 0 / 0 | 24 / 26 |
| 4909725 | Exact | 0 | 0 / 0 | 0 / 0 | 40 / 40 |
| 4909277 | Exact | 0 | 0 / 0 | 0 / 0 | 40 / 40 |

Exact training yields the correct word on two of four fresh
stock wrongs in each frame and all four stock exact controls.
On 4808102 the true training label was already in the list.
Other labels can produce the correct output while exact training
fails. That label is not the original stock choice. This does
not establish a regression in a delivered message. On 4904735
one edit loses correctness on 16/40 native and 14/40 flat.
The observations are selected and the perturbations dependent.

## Reproduction

Use [604fy setup and optional export checks](frames604fy-results.md#reproduction).
For each of the same ten stored observations reconstruct the
[native triangular fit](train516.py) and [closed path](train603c.py).
The gain estimate excludes the current symbol, as in the stock
pass. The previous diagnostic excluded a full modulo-four fold.
Preserve masks and correlations. For every case compare complete
output words at option indices 0, 384, 768, 1152 and the nearest
training word with lexical tie break. All five were distinct on
every input. All 100 comparisons matched the recorded C++ outputs.

~~~sh
python3 -B -m unittest test_teacher604gd test_quarters604gc test_window604gb test_witness604ga test_missing604fz test_frames604fy test_bounds604fx test_terms604fw test_union604fv test_front604fu
python3 -B teacher604gd.py
~~~

All 30 targeted checks passed. Require exact counts. This tests
only the second pass on fixed observations. No receiver candidate.

## Next check 604ge

Sindri · P0 I01 / R03. On these same ten cases compare the
exact training word against the resulting decoded word under
the fixed exact-training gains. Check the direct four-way
symbol metric against the separate bit metrics used for the
closed path. Require the reconstructed soft inputs to match
the replay and the decoded path to score at least as high as
truth on the bit metric. Record strict sign reversals, identical
outputs, ties and margins by ten-symbol group in both frames.
A reversal motivates testing a different metric, without
claiming that truth wins against every path.

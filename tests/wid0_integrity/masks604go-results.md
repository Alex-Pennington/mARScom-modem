# 604go · Nine three-position masks can recover the missing word with exact training

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](attain604gn-results.md#next-check-604go) · [Analysis](masks604go.py)
· [Tests](test_masks604go.py)

**On 4801966, nine triples admit a strict win in both frames.**
The [original mask](teacher604gd-results.md) left 25 of 40 bits
wrong even when supplied with the true training word. Keeping this
training fixed, extra correlations already present at three symbols
suffice to recover all 40 bits. Every feasible triple includes
symbol 16. This search uses the answer for training and selection.
It establishes neither a receiver change nor a message gain.

## Joint test

Start with [all 9,880 triples](extent604gm-results.md) and the
[12 left by the independent bounds](attain604gn-results.md).
Use the same additive mask against every rival and in both
frames. The 10 sites in these triples use only the center in
the unmodified pass. Enumerate 16,384 supersets per site.
Each mask gives four bit scores signed toward the true bits,
two native and two flat. A rival's deficit increases by twice
the change of each signed coordinate on which its bit differs
from truth, with no contribution from matching bits. Thus
replacing a mask with one at least as good on all four cannot
lose a strict win. Keep one representative of each maximal row.

Check all 491,536 resulting combinations against 112 native and
119 flat legal rivals. Retain ties within 1e−8. The surviving
14,924 rows are possible choices, not a count of exact wins.
Within each surviving triple probe the row maximizing the worst
margin against this set. Recompute the full closed path in both
frames and compare to a separate RAKE calculation using the same closed-path solver.
Require a win even after subtracting 1e−5 from each signed bit.
For a strict loss, use the newly decoded rival as another
constraint and check all remaining rows on that triple.

| Symbols | Combinations | Survive initial rivals | Strict example in both |
|---|---:|---:|---|
| 15, 16, 17 | 358,336 | 0 | No |
| 15, 16, 22 | 130,304 | 14,394 | Yes |
| 16, 17, 19 | 22 | 7 | Yes |
| 16, 17, 22 | 176 | 126 | Yes |
| 16, 17, 30 | 330 | 0 | No |
| 16, 17, 37 | 132 | 24 | No |
| 16, 19, 22 | 8 | 8 | Yes |
| 16, 19, 26 | 4 | 4 | Yes |
| 16, 22, 26 | 32 | 32 | Yes |
| 16, 22, 27 | 552 | 102 | Yes |
| 16, 22, 30 | 120 | 4 | Yes |
| 16, 22, 34 | 1,520 | 223 | Yes |

For (16, 17, 37) one additional full-path probe excluded
all 24 survivors. Each other nonempty triple succeeded on
its first probe. No numerical ties blocked a decision.
The scope is one selected word, two views of the same signal,
fixed gains, the original centers and additive masks only.

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction). The
standalone script reconstructs the 604gm and 604gn screens.
This run reused their stored results and correlations. Require
the table counts, nine feasible triples and identical full words
between the two metric calculations. All 16 targeted tests passed.

~~~sh
python3 -B -m unittest test_masks604go test_attain604gn test_extent604gm test_third604gl test_force604gk
python3 -B masks604go.py
~~~

## Next check 604gp

Sindri · P0 I01 / R03. Freeze the first certified example on
each of these nine triples. On 4801966 substitute each of the
1,536 original blind training proposals for the exact training.
Compare against its stored native and flat outputs. Require
an exact word in both frames from the same proposal and mask.
On the nine separate stored inputs add the same offsets to
the original masks and compare option indices 0, 384, 768 and
1152. Count paired gains, losses and changed wrong words.
Require zero exact losses. No new signals or output changes.
Even a pass would still require an answer-independent way
to choose the sites and masks, followed by fresh controls.

## December 30 · Independent check of the nine successes

Both original metric implementations called the same Python
trellis solver. The [additional check](margin604go.py) feeds
all nine exact-training soft arrays for both frames to the
[unmodified C++ solver](closed604gq.cpp). All 18 outputs matched
truth. An independent forward recurrence holds out the exact
prefix, tracks every already divergent path by start and current
state and admits each possible first differing bit. The diagonal
maximum at termination gives the strongest other closed path.
The reference score matched the cyclic parity calculation within
1e−8. The [short-word tests](test_margin604go.py) compare this
recurrence to all bit strings of lengths 6, 7 and 9, including
cases where the excluded word does not win.

| Sites | Native lead | Flat lead |
|---|---:|---:|
| 15, 16, 22 | 50.288 | 9.613 |
| 16, 17, 19 | 64.202 | 23.629 |
| 16, 17, 22 | 110.782 | 111.416 |
| 16, 19, 22 | 128.401 | 112.305 |
| 16, 19, 26 | 30.149 | 17.960 |
| 16, 22, 26 | 50.288 | 9.248 |
| 16, 22, 27 | 13.875 | 40.172 |
| 16, 22, 30 | 5.328 | 10.863 |
| 16, 22, 34 | 65.777 | 57.721 |

Use the setup above and g++ with C++17. Run
`python3 -B -m unittest test_margin604go` and
`python3 -B margin604go.py`. Require exact output identity
and the margins within 0.001. The calculation checks the solver
on the same soft inputs, with no independent signal sampling.
The [disjoint check](disjoint604gt-results.md) rejects transfer
of the example at (16, 19, 22).

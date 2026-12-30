# 604ep · No common two-tap ratio separates the expanded comparisons

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject the fitted one-third earlier weight.** It still confirms
7/7 exact and 0/3 wrong proposals on the fitted comparison. It
also confirms 4/54 additional wrong proposals. Two falsifying
words occur on a separate signal from the original three wrong
proposals. The added rivals share previously used waveforms and
are not independent trials.

[Plan](paired604eo-results.md#next-check-604ep) ·
[analysis](challenge604ep.py) · [tests](test_challenge604ep.py)

For the top eight in each of eight saved lists, refit once per
proposal and compare it against **every** other word in its list.
Margin is the smallest proposal lead using one third earlier and
two thirds center. The four false confirmations are below.

| Signal / block / rank | Errors | Margin | Earlier weights that confirm |
|---|---:|---:|---|
| 4803416 / 2 / 3 | 20 | 25.234994 | (0.183382, 0.489207) |
| 4803416 / 2 / 5 | 22 | 15.330162 | (0.273210, 0.442303) |
| 4801523 / 2 / 2 | 15 | 24.269970 | (0.280625, 1] |
| 4801523 / 2 / 6 | 18 | 6.132727 | (0.245564, 0.377474) |

## Why retuning cannot work

Preserving the exact 4801523/2 word requires an earlier weight
above 0.190640311. The wrong third-ranked word on 4803416/2
confirms from below that bound to 0.489207029. Before that
interval ends, the wrong runner-up on 4801523/2 starts confirming
at 0.280624773 and continues through one. Their union covers
every weight that preserves the exact word. The complete interval
check also tests endpoints and finds no solution. This rules out
constant nonnegative tap weights on these self-trained scores.
No decoder change, acceptance claim or independent signal test.

## Reproduce

Use B from [604eo](paired604eo-results.md#reproduce). Require exact
counts, no feasible ratio and margins within 1e−6. Two tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/challenge604ep.py" "$B"
(cd "$P" && python3 -B -m unittest test_challenge604ep)
~~~

## Next check 604eq

Sindri, P0 I01 / I04 / R03. Compare each pair in each top eight
using only the other six proposals as training labels. Fix equal
tap weights. Require unanimous positive differences above 1e−9
against every opponent across the six fits. Check their arithmetic
mean separately to distinguish dissent from a reversed mean.
Require seven exact winners, zero wrong winners and abstention on
the missing-reference block 6. Diagnose conflicts by identifying
which fits disagree. No wider testing until a rule passes.

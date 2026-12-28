# 666 · Can early phase persistence settle 150L polarity?

December 28, 2026 · Sindri · P0 I15 · Pre-release evidence only

Reuse all first stream blocks from [646](votes646-results.md),
[647](persist647-results.md) and [652](ramp652-results.md).
Exclude file fallback. Count paired full/cut captures once when identical.
Score the first 686 bits without flush against the emitted prefix and truth.
Keep rejected prefixes separate from actual delivered wrongs. Do not infer
a terminal marker from the sign. Do not use later blocks or delivery flags
for any feature.

Exploratory, after looking at examples from these studies, find the shortest
run of consecutive opposed probe frames after the native five-frame decision
that flags every inverted prefix and no exact one. Report first threshold
crossing, any collisions and whether the evidence was available by first
release. Use frames 5–285 inclusive, normalized real projection as in 646.
Frame indices describe positions inside an already buffered block.

Test that run length on two disjoint codec inputs (mt19937 seeds 6660101
and 6660102, 200 low bytes each). Start negative, turn positive at frame 8,
return negative at exclusive ends 20, 28, 36, 52, 76, 100, 144, 200, 264,
or stay positive to 288. Invert whole frames including probes. Pair with
unchanged negative and positive controls. Hold SNR at +2 dB. Measure errors
for both signs, compare shared prefix length with the sustained control.
As a second test, compare the first crossing with a full-block majority.
A flag on an exact native prefix or a miss on an exact opposite-only
prefix rules out automatic action. Count neither-exact separately.
Keep the [648](majority648-results.md) crossed controls binding even if a
statistic separates this subset. No delivery change, RF or Pi inference.
Require zero wrong passes, false ends, extensions and valid losses before
considering any candidate. Protect unmarked interoperability and all 49
Appendix C recoveries.

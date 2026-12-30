# 604gm · Three forced positions are necessary and sometimes sufficient

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnostic

[Plan](third604gl-results.md#next-check-604gm) · [Analysis](extent604gm.py)
· [Tests](test_extent604gm.py) · [Tie check](force604gk-results.md#locality-and-tie-checks--december-30)

**On 4801966, no single symbol or pair can resolve the 25-bit
word error by changing only the associated bit scores.** Forcing
the correct coded labels at three positions gives 67 choices
that work in both frames. This is a lower bound on the extent of
a correction at fixed outside scores. The transmitter labels are
known only to the experiment. No blind correction was made.

## All position choices on 4801966

| Positions | Choices | Exact native | Exact flat | Exact in both |
|---|---:|---:|---:|---:|
| One | 40 | 0 | 0 | 0 |
| Two | 780 | 0 | 0 | 0 |
| Three | 9,880 | 75 | 69 | 67 |

The lexically first common triple is (7, 16, 22). Among the 67,
nine include 17, four include 33 and none include both, consistent
with [604gl](third604gl-results.md). Symbol 16 appears in 50.
These counts describe one word, with overlapping sets of positions
and correlated frames. They do not predict a repair rate.

On the positive control 4808102, six single positions succeed in
native, nine in flat. The six common choices are 3, 10, 13, 17,
20 and 23. The search stops there on this control.

## Exhaustive coverage without a full decode per choice

For each still-unresolved choice force the encoded labels as in
[604gk](force604gk-results.md). A strictly better legal word
disqualifies every subset of the positions where its labels
match truth. Retain these witnesses across sizes. At each size
independently rescore all retained paths in trellis order,
rebuild the excluded sets from their matching labels and verify
that the remaining set equals the list of certified successes.
Each success must still win when every unconstrained soft value
is moved 1e−5 against truth, excluding ties. Cases with inadequate
separation stop the analysis.

On 4801966, native required 5, 25 and 157 primary constrained
solves for singles, pairs and triples. Flat required 5, 26 and
157. The final lists held 112 and 119 strict witnesses respectively.
These are counts of diagnostic calls, excluding the additional
tie checks. No time or production cost claim.

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction) and optional
export checks. Only two stored records were used. Require exact
sets and counts. The subset test compares the shortcut with direct
enumeration on a small separate fixture. All 18 targeted tests passed.

~~~sh
python3 -B -m unittest test_force604gk test_extent604gm test_offsets604gj test_third604gl test_geometry604gi test_center604gh
python3 -B extent604gm.py
~~~

## Next check 604gn

Sindri · P0 I01 / R03. On the 67 common triples, bound what
the original gain fit and stored observations can do without
supplying forced bits. At each chosen symbol consider every
superset of its current mask using the 15 stored fingers. Keep
the remaining scores and exact training fixed. Against each
previously verified wrong rival, maximize the truth-minus-rival
bit margin separately at the three positions, recomputing both
maxima in each soft bit. If even that upper bound is negative,
the triple cannot work. Require a strict witness to exclude a
choice. Report any survivors as unresolved, with no assumption
that different rivals share an optimizing mask. No receiver edit.

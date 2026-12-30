# 604gx · Keeping the original list still excludes truth on 4801458

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](joint604gw-results.md#next-check-604gx) · [Analysis](merge604gx.py)
· [Tests](test_merge604gx.py) · [Disjoint inputs](disjoint604gt-results.md)

**Reject the union as a way to protect correct proposals
through ranking.** The sole correct agreement on 4801458
stays in the combined list and gains a second vote. Both
frames exclude that word after ranking. The wrong word at
index 877 becomes more frequent, but it scores below truth.
Three other rivals each have enough votes and a higher score
to remove truth. No delivery was attempted.

## Pairing and rank

At each of the 1,536 training indices first require full-word
agreement across native and flat within an arm. Take the set
of distinct agreed words at that index across the original
and added arm. Count one vote per word per index. A split
cannot create cross-arm agreement. Retain words undominated
on support and [fold-excluded score](held604ft.py) using the
original finger selection throughout.

The table gives results in each frame. The counts and ranks
match between views. Direct rival identities were compared as
full words. Equal counts alone do not imply identical lists.

| Seed | Arm added | Distinct | Truth votes | Count rank | Score rank | Dominators | Survivors | Truth survives |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 4801458 | None | 36 | 1 | 19 | 5 | 4 | 3 | No |
| 4801458 | Selected | 75 | 2 | 30 | 6 | 3 | 4 | No |
| 4801458 | Shifted | 76 | 11 | 10 | 7 | 2 | 4 | No |
| 4900523 | None | 15 | 282 | 1 | 1 | 0 | 1 | Yes |
| 4900523 | Selected | 20 | 508 | 1 | 1 | 0 | 1 | Yes |
| 4900523 | Shifted | 22 | 295 | 1 | 1 | 0 | 1 | Yes |

Both stock-exact inputs keep one correct word with 1,536
votes in every arm. On 4801458 both expansions introduce
one new surviving wrong word per frame. There are no wrong
singletons here. On 4900523 both expansions preserve the
original correct singleton even though the stock message
was wrong. The four inputs were selected by outcome and
previously inspected. This is a paired diagnosis on stored
lists, not a fresh rate estimate.

## Tracing the three direct losses

On 4801458 the 21-bit rival replacing the correct agreement
at index 877 already had 742 votes. Its count rises to 975
in the selected union and 762 in the shifted union. Truth
leads it by 432.438 native and 413.938 flat. It survives
because no other word has as many votes. The actual blockers
in the selected union have the following advantages over truth.

| Rival votes | Native score lead | Flat score lead |
|---:|---:|---:|
| 2 | 179.715 | 137.369 |
| 9 | 264.700 | 263.946 |
| 171 | 124.857 | 115.483 |

At 4900523 indices 848 and 1145 both produce the same
14-bit rival. Its original 53 votes rise to 77 in the selected
union and 54 in the shifted union. Truth leads it by 1,329.710
native and 1,310.481 flat and has more support in every arm.
This rival never survives the screen.

## Reproduction

Use [604gt setup](disjoint604gt-results.md#reproduction).
This analysis used the same saved C++ word lists. Require
exact counts and rank, and margins within 0.001. All 456
tests in the integrity directory passed.

~~~sh
python3 -B -m unittest test_merge604gx test_joint604gw test_fingers604gv test_sites604gu test_disjoint604gt
python3 -B merge604gx.py
~~~

## Next check 604gy

Sindri · P0 I01 / R03. Use the [fit and penalty decomposition](terms604fw.py)
on all four 604gt inputs, keeping the union and support fixed.
For each arm and frame derive the interval of gain scale
0 < s ≤ 1 where truth survives all rivals while all three
existing exact singletons stay unique. Check bounds against
every word and test for new surviving wrongs and wrong
singletons. Identify any incompatible rivals by support,
distance and score terms. Keep the shifted control separate.
Changing the rankings cannot establish delivery safety.

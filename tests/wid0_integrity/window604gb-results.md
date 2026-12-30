# 604gb · Removing ten score contributions repairs one ranking and damages another

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](witness604ga-results.md#next-check-604gb) · [Analysis](window604gb.py)
· [Tests](test_window604gb.py)

**Reject dropping symbols 10–19.** At fixed gain estimates, omitting
these terms lets the missing word on 4801966 beat all 47 union rivals
in both frames. On 4902794, where it used to beat all 112 rivals,
the true word now loses strict superiority against six native and
four flat rivals. Changing only the gain fit fails on 4801966.
The correct word still does not appear in either list on that case.

## Full gain on stored words

Omit the ten symbols from the score, from the fit as gain donors,
or from both. Renormalize retained donor weights for each fit,
maintaining the modulo-four exclusion. A margin is the reference
score minus the listed rival score. Each frame uses the same
47 rival identities. Counts include ties against the reference.

| 4801966 | Native vs original leader | Native vs best remaining rival | Native at or above truth | Flat vs original leader | Flat vs best remaining rival | Flat at or above truth |
|---|---:|---:|---:|---:|---:|---:|
| Unchanged | −579.882 | −579.882 | 19 | −609.889 | −609.889 | 21 |
| Score | +225.062 | +87.041 | 0 | +211.818 | +63.480 | 0 |
| Fit | −297.424 | −297.424 | 12 | −340.035 | −340.035 | 16 |
| Both | +290.737 | +68.958 | 0 | +298.464 | +65.626 | 0 |

Dropping contributions has a different effect from removing
their influence on other symbols. The strongest remaining rival
after either omission of score terms differs by 23 bits native
and 29 flat. Looking only at the original 17-bit rival would
overstate the margins.

## Paired controls

Count crossings of a strict truth win on the same 561 word pairs
in each frame. A gain crosses from nonpositive to positive.
A loss crosses in the opposite direction. Pairs share observations
and are neither independent trials nor payload deliveries.

| Omission | Native gains / losses | Flat gains / losses | 4902794 losses native / flat |
|---|---:|---:|---:|
| Score | 19 / 38 | 21 / 39 | 6 / 4 |
| Fit | 10 / 18 | 7 / 5 | 0 / 0 |
| Both | 19 / 35 | 21 / 36 | 8 / 5 |

4808102 and 4904698 retain all strict wins under each operation.
4808152 beats all rivals when only the fit changes, while 4904735
then loses 16 native and four flat previously positive margins.
Four exact controls lack distinct union rivals and cannot test
comparative ranking.

No supported operation on any other contiguous quarter yields
a strict win over all 47 rivals on 4801966. Removing all donors
from 0–9 leaves symbols 0–2 without support. Removing 30–39
does the same to 37–39. Mark these fit-only controls unsupported.
Removing both terms and donors is defined on the remaining rows.
No imputation or expansion of the fit window.

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction) with optional
export checks. The analysis reused the ten saved observations.
All 24 targeted tests passed. Require exact counts and margins
within 0.001. Output columns after arm give number of rivals,
baseline and revised counts at or above truth, losses, gains,
margin against original leader, worst margin and its bit distance.

~~~sh
python3 -B -m unittest test_window604gb test_witness604ga test_missing604fz test_frames604fy test_bounds604fx test_terms604fw test_union604fv test_front604fu
python3 -B window604gb.py
~~~

## Next check 604gc

Sindri · P0 I01 / R03. At unchanged full gain estimates test
whether any one set of nonnegative weights on the four consecutive
ten-symbol groups can retain every previously positive pairwise
margin and beat all 47 rivals on 4801966. Normalize weights to
sum to one. Test frames separately. If feasible also check every
union rival on all cases. Require a directly checked positive
margin on all required pairs or a nonnegative combination of
constraints proving impossibility. Keep the same stored records.
Use results only to diagnose feasibility. No tuned receiver.

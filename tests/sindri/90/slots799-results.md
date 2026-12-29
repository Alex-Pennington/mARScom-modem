# 799 · Separate curves fit one wrong 150S release and fail to transfer

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/954bccae4cdfe665045744966b963ac134616314/SINDRI_STATUS.md)

**Reject four fixed monotone repeat curves followed by uncapped addition.**
There is a fit for 6760102, unlike [798](shape798-results.md). Its
minimum closed-path cost is +80. Keeping it fixed gives a cheaper rival
on all nine other selected wrongs and all three exact controls
(−14548, −11006, −6280). The fit used truth. These costs describe
block 7 only and measure no actual delivery changes.

## Could a different fit work?

No fit gives strictly positive margins even on the subset 6700101,
6770101, 6750102 and 6760102. The [integer checker](slots799.py)
uses 15 rival paths on those four seeds only. No control is needed
to prove this obstruction. The scope is one odd nondecreasing function
per repeat position, shared across cases and coded bits.

For each changed coded position compute the [798 threshold counts](shape798-results.md#integer-check)
separately by repeat. Multiply each rival's counts by its positive
integer multiplier and add across rivals. All 512 coefficients are
nonpositive. Each row below gives the initial strictly negative range.
All later entries are zero.

| Repeat index | Thresholds | Minimum | Maximum in range |
|---:|---|---:|---:|
| 0 | 1–83 | −694 | −1 |
| 1 | 1–106 | −1977 | −1 |
| 2 | 1–93 | −1640 | −2 |
| 3 | 1–82 | −1479 | −1 |

The weighted sum of rival costs is nonpositive for every choice of
nonnegative curve increments. Thus at least one rival beats or ties
truth. If any curve increases within its listed range, at least one
wins strictly. This does not rule out conditioning on agreement,
ordering repeats by observed magnitude or clipping after summation.

## Reproduction

After [685](repeats685-results.md#reproduction), run
`python3 -B "$p/slots799.py" "$d/685"`. The checker re-encodes the
input differences and verifies all coefficients from the retained
observations. Expect the exact integers above. No optimization package
is needed. To find the witnesses, the search added violating paths to
a linear program requiring unit margin and minimizing the sum of
increments. On infeasibility it combined known rows with nonnegative
weights, rewarded negative coefficients up to unit slack, then scaled
and rounded the weights and checked them exactly. The fit and proof
are diagnostic. Neither changes the receiver. Keep the sparse event
that crosses the block boundary separate.

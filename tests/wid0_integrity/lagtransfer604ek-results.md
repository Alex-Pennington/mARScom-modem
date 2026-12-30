# 604ek · Separate lag weights retain six eligible leaders

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Pass this narrow ranking check only.** The frozen score preserves
all six eligible correct leaders from [604eb](neighbor604eb-results.md)
and [604ec](transfer604ec-results.md), including a word that stock
missed by 27 bits. No additional repair. These six words come from
three signals and 88 other words have different tap geometries.
This does not establish a rate or solve the absent proposal.

[Plan and weights](lagbound604ej-results.md#next-check-604ek) ·
[rescore](lagtransfer604ek.py) · [tests](test_lagtransfer604ek.py)

Exclude all nine 4803416 words from the 103 cached lists. Among
the remaining 94, the eligible counts are 3/28 on 604eb, 3/34 on
604dw and 0/32 on 604dy. Require exactly the earlier and center
taps from one of the discovery blocks. Reconstruct original scores
before applying the rounded weights. Margin is reference minus best
wrong score. No ties within 1e−9.

| Signal / block | Earlier offset | Stock errors | Margin |
|---|---:|---:|---:|
| 4903364 / 1 | −1 | 0 | 4515.075925 |
| 4905631 / 1 | −1 | 0 | 7811.622196 |
| 4905631 / 5 | −1 | 0 | 3576.067664 |
| 4801523 / 1 | −1 | 0 | 184.197207 |
| 4801523 / 2 | −1 | 27 | 375.912303 |
| 4801523 / 4 | −2 | 0 | 5651.679392 |

On the discovery pools the rounded weights give leads of 292.168915
and 200.787064 for blocks 2 and 6. Block 6 is scored separately,
outside the proposals. No new receiver candidate or delivery.

## Reproduce

Use B from [604ej](lagbound604ej-results.md#reproduce), including
the saved 604eb and 604ec proposals. Match counts and signs exactly,
margins within 1e−6. Two targeted tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/lagtransfer604ek.py" "$B"
(cd "$P" && python3 -B -m unittest test_lagtransfer604ek)
~~~

## Next check 604el

Sindri, I01 / R03. Challenge the frozen weights on the 604eg phase
rivals that displaced both references. Merge both phase variants
into each 604eh pool. Then use the fixed lag weights to generate
joint proposals with first and refined labels, both active taps
over all positions and the unchanged edge normalization. Require
strict exact leaders from actual lists on both blocks. Check
self-trained digit sums against the frozen score. On failure,
separate coverage from ranking and assess reference-only training
as a diagnostic. Preserve the six controls and 32126442.

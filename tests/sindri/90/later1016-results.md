# 1016 · The later rival depends on a narrow cost margin

December 29 · Sindri · I22-P · Preliminary offline diagnostic

With correct states at 678 and 720, the sole cheaper rival on noisy
10030102 flips bits 687, 688, 694, 696–699 and 702 in transmit order.
Its excess cost is −12 across 18 changed coded positions. The same XOR
difference costs +2112 on noisy 10030101 and +4572 on each intact input.

Erase each contributing coded observation separately and recount all
closed paths in that interval. On 10030102 noise, 10 erasures leave truth
alone in first place, four leave one cheaper rival, three leave two and
one leaves four. No other ties. On noisy 10030101, 15 leave truth alone
in first place and three introduce a cheaper rival. Critically, erasing
1416 or 1417 restores first place on 10030102 but loses it on 10030101.
Both intact inputs remain first through all 18 erasures.

**Reject a fixed erasure based on this contrast.** The observation set
was identified with known truth. These are paired perturbations of
cached costs with oracle boundaries, not delivery gains. Next compare
the reliability evidence at 1416–1417 before quantization in the
available traces and identify any missing pre-quantization data.

From the root with [1003 cache](fresh1003-results.md#reproduction) run
`python3 -B tests/sindri/90/later1016.py "$FRESH"`. Require exact
counts above. The [driver](later1016.py) compares the encoded difference
to the minimum and checks the one-rival count from [1015](split1015-results.md).

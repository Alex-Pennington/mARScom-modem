# 604am · Requiring unanimous winners prevents both repairs

December 30 · Sindri · P0 I01 / R04 · Preliminary [frozen check](worst604al-results.md#next-check-604am).
**Reject strict unanimity.** Each view had a unique best word,
but the views disagreed on every damaged target. The [observer](agree604am.py)
keeps native if the union of best sets has more than one element.
Ranks include native and count one plus the words scoring strictly
higher than truth. Columns omit symbols 0–9, 10–19, 20–29 and
30–39 in that order, holding all fits fixed.

| Seed / block | Truth ranks stock | Truth ranks flat | Distinct leaders both | Errors before and after |
|---|---|---|---:|---:|
| 29126416 / 2 | 244, 503, 417, 337 | 232, 476, 433, 332 | 4 | 16 |
| 29126415 / 0 | 1, 1, 1, 24 | 1, 1, 1, 26 | 2 | 23 |
| 4804272 at 1 ms / 0 | 28, 3, 1, 1 | 36, 5, 1, 1 | 3 | 15 |
| 4810230 / 5 | 1, 1, 1, 1 | 1, 1, 1, 1 | 1 | 0 |
| 4900787 / 1 | 4, 3, 7, 3 | 7, 8, 9, 2 | 4 | 0 |

The four-way split on 29126416 also occurs on an exact stock repair.
Disagreement alone cannot diagnose corruption. Even a strict majority
would miss the 1 ms word. Stop tuning the vote on these failures.
Both arms match their uninstrumented outputs and waveforms. No
receiver change, new independent input or delivery gain.

Use the [604ad setup](shared604ad-results.md), require exact table
values and four singleton best sets per arm.

~~~sh
D=$(mktemp -d)
python3 -B tests/wid0_integrity/agree604am.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_agree604am)
~~~

## Next check 604an

Return to the separate [604ah](coherent604ah-results.md) coverage
gap. Measure the exact within-state rank of truth on the coherent
metrics for 29126412 block 3, 29126415 block 4 and 29126417 block 0.
Test whether doubling width from 24 to 48 could include all three
on either arm. Use [520](missing520.py) with correct deinterleaving
and assert agreement with native lists on the represented 29126415
block 0 and 29126416 block 2. Check the +8 dB counterparts, unchanged
waveforms and normalized outputs. No expanded receiver search.

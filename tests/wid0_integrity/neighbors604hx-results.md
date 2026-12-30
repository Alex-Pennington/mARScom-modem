# 604hx · One-bit support fails on both residual words

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary diagnostic

[Plan and source cases](views604hw-results.md#next-check-604hx) ·
[Analysis](neighbors604hx.py) · [Checks](test_neighbors604hx.py)

**Reject two-parent one-bit expansion for these residuals.** The
nearest 4903594 word has three training votes but provides just
one distinct parent of truth. On 4908586 even the nearest shared
word is 14 bits away. The two controls remain available without
any edit. This test measures reachability only.

Flip each of 40 positions on every distinct original proposal.
Omit existing words from the novel set. Retain novel words
with two or more distinct parents. Compare to truth after
enumeration. Each cell gives original / novel / retained novel.

| Seed / word | Compensated | Raw | Same path | Parents of missing truth in each view |
|---|---:|---:|---:|---:|
| 4903594 / 7 | 159 / 6344 / 12 | 150 / 5980 / 16 | 120 / 4786 / 10 | 1 |
| 4908586 / 2 | 81 / 3226 / 14 | 73 / 2908 / 12 | 36 / 1438 / 2 | 0 |
| 4805684 / 2 | 43 / 1718 / 2 | 49 / 1958 / 2 | 35 / 1400 / 0 | Already present |
| 39126404 / 2 | 129 / 5128 / 32 | 129 / 5124 / 30 | 71 / 2818 / 22 | Already present |

Used the four retained local 604hw traces. No new signals or
receiver decisions. For public reproduction from tests/wid0_integrity
use the [604ht setup](screen604ht-results.md#reproduction) and run
the commands below. The optional first argument is an existing
604hw trace directory with seed.out and seed.err for each case.

~~~sh
python3 -B -m unittest test_neighbors604hx test_views604hw
python3 -B neighbors604hx.py
~~~

Next, prioritize the newly reported wrong deliveries in
[604hy](arm604hu-results.md#next-check-604hy). The two residuals
remain open for evidence beyond single-bit support.

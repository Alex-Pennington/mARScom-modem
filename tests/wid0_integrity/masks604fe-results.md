# 604fe · Which finger selection transfers a wrong word?

December 30 · Sindri · P0 I01 / R03 · preliminary

[Plan](exchange604fc-results.md#next-check-604fe) · [Selection transfers](masks604fe.py)
· [Disjoint exposure](exposure604fe.py) · [Tests](test_masks604fe.py)

**On 4803416, copying the energy and rescoring selections together
transfers all three decisions both ways with native entry state.**
Both messages remain wrong. There is no receiver proposal here.

In [the decoder](../../third_party/m110-modem/src/m110d/appd_walsh.h),
combining (1) and the saved set for rescoring (2) use pre-update
powers. First-pass energy (4) uses updated powers against the same
cutoff. Replay the observed sets at each use through all 40 symbols
of word 2. The center is always included. The only changed side
finger is −2, at positions 7 and 13 before update and 0, 6 and 13
after update. Positions are zero-based.

| Copied uses | A receiving A+B, first / final distance to donor | A+B receiving A, first / final distance to donor |
|---|---:|---:|
| Self | 20 / 13 | 20 / 13 |
| 1 | 20 / 13 | 18 / 23 |
| 2 | 20 / 13 | 20 / 20 |
| 1 + 2 | 20 / 13 | 18 / 21 |
| 4 | 0 / 19 | 0 / 0 |
| 1 + 4 | 0 / 19 | 0 / 0 |
| 2 + 4 | 0 / 0 | 0 / 0 |
| All | 0 / 0 | 0 / 0 |

Refined and final distances agree throughout. Exact self traces,
unchanged flat control, matching prefix, extended suffix, acquisition
and earlier words checked. No later final word changed. The
combination 2 + 4 is the smallest sufficient subset of these three
uses across both directions. Individual symbol necessity is untested.

## Four signals held out from selection experiments

Use the two generator orders and choose one wrong and one exact
three-arm archive stratum per order. Exclude previously named seeds
in the research directory at 3b577dbd. Require stock at the true
endpoint without recovery, word 2 wrong in the wrong stratum, −5 dB
and 0.5 ms. Prefer +6 dB secondary power and +75 Hz / +20 ppm, then lowest
SHA-256 of 604fe- followed by the decimal seed. All four regenerated
truth strings match. These are synthetic comparisons on x86_64.
Strata are outcome-selected, with different passbands by stratum.
No estimate of population risk or platform difference follows.

| Seed | Original stratum | Changed pre / post selections | First / final bit differences | Stock A → A+B |
|---|---|---:|---:|---|
| 4805682 | wrong | 4 / 6 | 24 / 0 | exact → exact |
| 4805360 | exact | 25 / 24 | 0 / 0 | missing → missing |
| 4905845 | wrong | 17 / 16 | 26 / 26 | 18 → 20 errors at 304 bits |
| 4902120 | exact | 1 / 6 | 0 / 0 | exact → exact |

All four match in acquisition, prefix and extended suffix within
pair. Both modified histories quiet the preamble. They are distinct
from the original archive condition. The missing pair has no EOM
after nine blocks in either arm. Preserve that loss of coverage
for investigation. Selection changes alone cannot diagnose wrong
delivery. Only one pair changes the final word. A/B differences
here do not yet prove selection sufficiency on another signal.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
From tests/wid0_integrity run the following without archive files.
Require the discrete tables above exactly.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B masks604fe.py
python3 -B exposure604fe.py
python3 -B -m unittest test_masks604fe test_exchange604fc test_split604fc test_trace604fa
~~~

## Next check 604ff

Sindri · P0 I01 / R03. Test 2 + 4 and all uses reciprocally on
4905845 with 4805682 and 4902120 as exact controls. Require donor
first and final decisions in both directions, unchanged self traces,
no changed exact control or other word. Check the unmodified
4805360 baseline, isolate the first stop after preamble quieting
and keep its missing endpoint separate. No release changes.

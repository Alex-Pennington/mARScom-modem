# 604ge · Separate bit scores reverse two exact-training comparisons

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](teacher604gd-results.md#next-check-604ge) · [Analysis](symbols604ge.py)
· [Checks](test_symbols604ge.py) · [Closed path](../../third_party/m110-modem/src/m110d/appd_walsh.h)

**With exact training the direct symbol score prefers truth
to the bit-optimal word on two of three failing inputs in
each frame.** Those inputs are 4808152 and 4808102. On 4801966
even the direct score prefers the wrong word. These are pairwise
comparisons on fixed observations, with no blind delivery claim.

### Interpretation clarified December 30

The decoder maximizes the bit objective over all 64 closed start
states. The transmitted word is feasible, so its bit score minus
the optimum cannot be positive. This sign is a consistency check.
The informative comparison here is the sign of the direct symbol
margin. Its own global optimum is unknown. The gains depend on
reference labels and the margins have no noise normalization.
[604gf](pool604gf-results.md) compares a finite list under four
fixed training choices and records a lost comparison.

## Word 2 at fixed exact-training gains

Each margin is truth minus the output of the closed path decoder.
Positive values favor truth. The two metrics use different scales.
Split each word into consecutive groups of ten symbols from zero.

| Seed | Frame | Wrong bits | Direct symbol margin | Separate bit margin |
|---|---|---:|---:|---:|
| 4808152 | Native | 22 | +558.158 | −114.067 |
| 4808152 | Flat | 23 | +755.875 | −130.850 |
| 4808102 | Native | 26 | +420.981 | −297.560 |
| 4808102 | Flat | 26 | +437.401 | −211.138 |
| 4801966 | Native | 25 | −75.441 | −822.015 |
| 4801966 | Flat | 25 | −91.006 | −803.146 |

Full word comparison confirms the same wrong output across
frames on 4808102 and 4801966. The outputs on 4808152 differ.
The other seven cases returned truth in both frames. No distinct
competitor tied truth in these six comparisons.

| Seed | Frame | Direct margins by group | Bit margins by group |
|---|---|---|---|
| 4808152 | Native | +177, +34, +34, +313 | −42, +25, −26, −71 |
| 4808152 | Flat | +224, +476, −181, +238 | +65, +372, −261, −307 |
| 4808102 | Native | +279, +470, −328, 0 | +569, +325, −1,191, 0 |
| 4808102 | Flat | +286, +467, −316, 0 | +563, +363, −1,136, 0 |
| 4801966 | Native | −14, −136, −32, +107 | −28, −623, −330, +159 |
| 4801966 | Flat | −13, −145, −39, +106 | −27, −615, −322, +161 |

For each selected finger use the original triangular gain fit
excluding the current symbol. For each Walsh label sum the real
correlation times conjugate gain. The direct metric uses the
entry for the encoded label. The receiver instead forms one soft
value for each bit by subtracting the best label with bit one
from the best with bit zero. Add each soft value with the sign
specified by the coded bit, as in the closed path search. The
two best alternatives need not come from a single label. The
test includes a two-symbol example of this ranking reversal.

## Reproduce

Use [604fy setup](frames604fy-results.md#reproduction) and optional
export checks. This run reused the ten observations. All 100
original path checks passed. Reconstructed soft values agreed
with [604gd](teacher604gd-results.md) within 1e−9 absolute and
1e−12 relative tolerance. All 33 targeted tests passed. Compare
signs and counts exactly and total margins within 0.001.

~~~sh
python3 -B -m unittest test_symbols604ge test_teacher604gd test_quarters604gc test_window604gb test_witness604ga test_missing604fz test_frames604fy test_bounds604fx test_terms604fw test_union604fv test_front604fu
python3 -B symbols604ge.py
~~~

## Next check 604gf

Sindri · P0 I01 / R03. Keep the same ten observations. Compare
both scores across all distinct training and union labels at
fixed gains from training indices 0, 384, 768 and 1152. Report
reference training separately. Exclude truth from the rival set,
score it separately and flag actual list membership. Check
the original bit winners against the recorded C++ options.
Require a strict direct win at a blind index on both reversal
cases and no lost unique bit win. Inspect 4801966 separately.
Do not select an index using truth or count a word as a delivery.

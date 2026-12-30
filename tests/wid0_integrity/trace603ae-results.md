# 603ae · The adjacent damaged word never entered recovery

December 29 · Sindri · P0 I20 · Preliminary [frozen diagnostic](agree603ad-results.md#next-check-603ae).
In an observer on the 603ad trial, train the same union of rake
fingers twice on every complete payload word. Use first-pass labels
for one estimate and native refinement for the other. Neither estimate
alters receiver decisions. Check the six-bit circular mapping and
all received bytes against the prior outputs.

| Seed and block | Mean correlation | Alternate wins / calls | First → refinement | Union from first / refined | Final errors |
|---|---:|---|---|---|---:|
| 4900245 b3 | 0.288122 | 0 / 0 | 19 → 24 | 0 / 0 | 24 |
| 4900245 b4 | 0.271464 | 1 / 1 | 15 → 25 | 0 / 0 | 0 |
| 4806902 b2 | 0.287582 | 1 / 1 | 24 → 17 | 17 / 17 | 0 |
| 4801301 b1 | 0.257279 | 1 / 1 | 24 → 0 | 0 / 0 | 0 |

The other seven full payload words were exact at every stage. All
three endpoints matched. Both union estimates recover the absent
block 3 but agree on 17 wrong bits in the exact 4806902 control.
**Reject unrestricted agreement.** Preserve existing alternate-win
recovery and all weak-block stops. The remaining 4900245 failure
is outside the veto path. Partial tail words were checked in the
payload comparison, excluded from full-word training statistics.

After [603q setup](truth603q-results.md#reproduction) run the
[observer](trace603ae.py) and require exact counts, correlations within
0.000001 and unchanged delivered bytes.

```sh
python3 -B "$PYTHONPATH/trace603ae.py" "$PWD/wid0-exports" trace603ae
```

## Next check 603af

Add a scratch-only branch to 603ad when the alternate loses and
0.25 ≤ mean correlation < 0.32 in SHORT. Use the union word only
if both estimates agree. Preserve native stopping and marker checks.
Test 4900245, 4806902, 4801301, then the first and last exact and
all seven correct-length wrong primary export controls with no recovery
in the same 4900245 channel cell across both architectures. Require
all three anchors exact, no lost exact, changed wrong, marker change
or new wrong. Stop at harm. Controls are selected by prior outcome.
A pass needs a separately frozen fresh screen including noise before
ARM validation. Earlier 603h used a different adjacent finger rule.

# 604du · Both fixed rankings fail on different words

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject both rules for direct selection.** Balanced ranks six
correct words first but leaves a 16-bit error at 4906657/6.
Equal weights place five first and win the opposite comparison.
Neither preserves integrity across the seven calls. Both would
select other wrong words on at least one damaged message.

[Plan](family604dt-results.md#next-check-604du) · [analysis](fixed604du.py)
· [tests](test_fixed604du.py). Balanced gives half to incoming-delay
fit and half to the mean of eight coherent measurements. Equal gives
one tenth to each 604dt column. Each margin is the normalized score of
truth minus the strongest other word. Negative means a wrong leader.

| Seed / block | Balanced rank | Margin | Equal rank | Margin |
|---|---:|---:|---:|---:|
| 4808480 / 0 | 1 | +0.021341471 | 2 | −0.041691591 |
| 4902755 / 4 | 1 | +0.076253810 | 14 | −0.065842844 |
| 4906657 / 6 | 6 | −0.021455257 | 1 | +0.027619435 |
| 4807680 / 1 | 1 | +0.410529679 | 1 | +0.345502377 |
| 4808480 / 1 | 1 | +0.325799082 | 1 | +0.290736683 |
| 4902755 / 3 | 1 | +0.143623128 | 1 | +0.105131505 |
| 4906657 / 8 | 1 | +0.145931295 | 1 | +0.151053679 |

Equal leaders on 4808480/0 and 4902755/4 have 18 and 23 errors.
For the one-parameter family combining incoming fit and mean
coherence, every margin exceeds 1e−8 only inside approximately
(0.377093425, 0.437724460) for the fit weight. The lower bound
comes from 4808480/0 and the upper from 4906657/6. This interval
was derived from truth and is excluded from independent testing.
No changed receiver output or generalization claim.

## Reproduce

Use the [604dt](family604dt-results.md#reproduce) environment and B.
Require exact ranks and agreement to 1e−8 on displayed numbers.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/fixed604du.py" "$B"
(cd "$P" && python3 -B -m unittest test_fixed604du)
~~~

## Next check 604dv

Sindri, I01 / R03. Test whether agreement of these two unchanged
leaders is itself unsafe. Keep native unless both choose the same
word with a margin above 1e−8 over their respective runners-up.
Exclude the 604dt optimizer and the inferred weight interval.
Use 604dj cells beyond rank four excluding 604dj, 604dk and 604dn
inputs. Among single-change cases take the first 0.5 ms WWW per
source and level in digest order (4806972, 4801523, 4903903) and
both remaining EEE (4802507, 4805598). No x86 −3 short WWW or
x86 EEE remains. No substitution. Score changed full words, separate
marker calls. Require a whole repair with no exact loss, changed
wrong payload or new wrong. This is a disjoint falsification test,
not authorization to change any receiver.

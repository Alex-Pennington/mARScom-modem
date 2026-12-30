# 1072 · The remaining coded evidence favors a wrong word

December 29 · Sindri · P0 I22 Playback · Preliminary
[frozen cost test](ambiguity1071-results.md#next-check-1072).

Re-encode the actual singleton and the transmitted bits. For each
supporting projection, sum the four repeats, clip to ±127 and
compute cost of chosen minus cost of truth. Negative favors the
chosen word. The [driver](cost1072.py) verifies the difference
against direct sums of individual branch costs.

| Native trace, seven steps at 657 | Supporting projections | Inside | Outside | Total range |
|---|---:|---|---|---|
| 10500101 erased, one error | 11 | 0 | 0 | 0 |
| 10500102 erased, three errors | 12 | 0 | −308 to −30 | −308 to −30 |
| 10500102 one eighth, three errors | 9 | +78 to +100 | −308 to −94 | −230 to −4 |

For 10500102 all supporting projections strictly prefer the wrong
path over truth. At one eighth strength the interval consistently
favors truth but cannot overcome the rest. The quarter projection
holding column 2 at stock comes closest at +90 −94 = −4.
The other signal reproduces the expected tie. No global optimum
claim, independent trials or actual receiver changes.

After [1050 setup](fresh1050-results.md#reproduction), require the
integer ranges and counts exactly.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cost1072.py "$D/cache1050"
~~~

## Next check 1073

On saved native 10500102 at steps 657–663, hold the three-error
rival fixed. Evaluate 2/8 through 7/8 with truncation. Track each
projection's pairwise cost crossing and the first return to a unique
exact intersection. Check all higher weights retain it. Compare to
the unattenuated result and keep other positions unchanged. No tuning
or interpretation as receiver gains.

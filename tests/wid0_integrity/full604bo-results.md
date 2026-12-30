# 604bo · Full observations leave one block with three superior local rivals

December 30 · Sindri · P0 I01 / I04 · Preliminary [full-word comparison](joint604bn-results.md#next-check-604bo).
With both halves restored and all cross terms retained, truth
strictly beats all 820 one- and two-bit neighbors on 15 of 16
blocks. At −3 dB on 29126415/4 two single changes and their
combination beat truth. **Local stability cannot establish recovery.**
In particular [604bg](proposals604bg-results.md) found three
superior distant rivals on 4802302/4 and 183 on 4906350/9.

| Block | Largest one-bit / two-bit margin | Matched +8 dB |
|---|---|---|
| 4803830 / 9 | −0.040639 / −0.022138 | — |
| 4802302 / 4 | −0.094095 / −0.071469 | — |
| 4905275 / 1 | −0.167072 / −0.101783 | — |
| 4803156 / 1 | −0.062795 / −0.083946 | — |
| 4904881 / 0 | −0.148937 / −0.116747 | — |
| 4906350 / 9 | −0.022239 / −0.010058 | — |
| 29126412 / 3 | −0.127504 / −0.060566 | −0.668975 / −0.573840 |
| 29126415 / 0 | −0.190064 / −0.025982 | −0.575936 / −0.444302 |
| 29126415 / 4 | +0.024945 / +0.027315 | −0.283882 / −0.253516 |
| 29126416 / 2 | −0.081292 / −0.068154 | −0.489616 / −0.474516 |
| 29126417 / 0 | −0.093771 / −0.046101 | −0.614495 / −0.501586 |

The [enumerator](full604bo.py) uses the 604bf fit, dividing
rival minus truth by mean truth energy over fingers. Changes are
to the 40 input bits before re-encoding. The [paired contrast](contrast604bo.py)
keeps the transmitted word and edits fixed. Flipping 22 or 36
changes ten digits each. Flipping both changes 18. The raw term
favors the edit at 22 and the double edit at both levels. The
phase contribution changes sign in all three comparisons. Margins
for 22, 36 and both are +0.024945, +0.019617 and +0.027315
at −3 dB versus −0.297125, −0.283882 and −0.502354 at +8 dB.
None of these alternatives occurs on either phase list at either
level. The two blocks on 29126415 share a source. No delivery test.

After [604bj setup](split604bj-results.md), require exact counts
and positions and margins within 0.00001.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/full604bo.py "$D"
python3 -B tests/wid0_integrity/contrast604bo.py "$D"
~~~

## Next check 604bp

I01 / I04, Sindri. Start from the two separate 604bi phase-list
leaders. For each take up to four strictly improving steps, each
to the best one- or two-bit neighbor under the frozen full score.
No reference during search. Record convergence, newly wrong words,
repairs, and wrong agreement. Reject on any lost exact leader or
wrong consensus. Compare both low and paired high controls.

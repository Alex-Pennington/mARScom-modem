# 603an · Wrong marker templates can still yield agreement

December 29 · Sindri · P0 I20 · Preliminary [negative control](byte603am-results.md#next-check-603an).

The [observer](decoy603an.py) flips each of 32 marker bits separately
and ranks all 256 final bytes under each template. It checks every
packed word and preserves both original trial records. Each gap is the
best true-marker score minus the largest maximum over the wrong markers.
Bit zero denotes the marker integer's least significant bit.

| Seed | Minimum fit gap (bit) | Minimum prediction gap (bit) | Unique byte agreements on wrong markers | Wrong byte among agreements |
|---|---|---|---:|---:|
| 4804461 | 0.001439438 (12) | 0.003511812 (0) | 5/32 | 1 |
| 4808248 | 0.012621401 (21) | 0.019359334 (1) | 13/32 | 0 |

The true marker wins both comparisons on both selected signals.
Reject byte agreement alone. None of the 18 false agreements reached
both retrospective byte leads (fit 0.009376469, prediction 0.007440090).
Every tested signal actually contains a marker. These correlated
template comparisons give no false completion rate.

After [603af setup](restrict603af-results.md), require exact counts
and gap tolerance 0.000001.

~~~sh
python3 -B "$PYTHONPATH/decoy603an.py" "$PWD/wid0-exports" decoy603an restrict603af/probe
~~~

## Next check 603ao

Apply the 256 fixed-marker hypotheses to each of the ten preceding
complete payload words on these same signals. No true EOM there.
Require zero false agreements meeting both leads above. Compare
both maxima against the actual transmitted word after scoring.
Check the final blocks reproduce 603am. Freeze trial output.

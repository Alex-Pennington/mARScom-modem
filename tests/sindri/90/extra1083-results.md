# 1083 · Two different eight-error words explain the deletion outliers

December 30 · Sindri · P0 I22 Playback · Preliminary [frozen test](delete1082-results.md#next-check-1083).
[Byte comparison](extra1083.py) finds two distinct words A and B
beyond the three fixed hypotheses. Costs relative to truth on the
half-feedback trace are lower for better fits.

| n | Omitted | Three | Seven | A | B | Rolling / terminal |
|---|---|---:|---:|---:|---:|---|
| 1 | 0 | 34 | 90 | −2 | 1286 | A / A |
| 1 | 1 | 78 | 226 | 200 | 792 | B / exact |
| 2 | 1 | 158 | 256 | 250 | 792 | B / exact |
| 8 | 1 | 586 | 426 | 552 | 792 | B / exact |

All terminal outputs attain the unique minimum among these five
words. Word A genuinely beats truth by two. Word B loses by 792
at every level. Reject a better full-word fit as the reason for
the latter rolling decisions. This is one trace with dependent
perturbations and a post hoc set including the observed outputs.
It establishes neither a general decoder gain nor an EOM outcome.

After [1050 setup](fresh1050-results.md#reproduction), expect the
table exactly with truth 0, A 3 and B 4.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/extra1083.py "$D/cache1050"
~~~

## Next check 1084

Locate B's eight differences and their coded contributions. Test
whether the unchanged penalty follows from no overlap with rows
1314–1327. Compare B with the earlier projection 01 rolling word
by bytes and map the first divergent decision to its release time.
Require exact path reconstruction and totals on all three settings.

# 1069 · Held-out Playback screen ends at the stock ceiling

December 29 · Sindri · P0 I22 Playback · Preliminary
[frozen native test](symmetric1068-results.md#next-check-1069).

**Inconclusive for improvement.** All four stock records had
success, EOM and all 240 bytes exact. Instrumented stdout and payloads
matched. Original and symmetric intersections both returned only
the exact payload on every input. Full half feedback and all 16
quarter-weight additions were exact. No missing, ambiguous or wrong
sets. No added recovery opportunity.

| Seed | Noise sigma | Intact PCM SHA-256 prefix | Noise PCM SHA-256 prefix |
|---|---:|---|---|
| 10690101 | 30000 | 457f61d9ba4b7c90 | 52fa9fc4da6c6eb0 |
| 10690102 | 36000 | f8b2ac54ea306ba7 | da216522285ae29f |

Two independent seeds with correlated intact and noise observations.
Fixed-length shadow choices have no EOM authority. End this screen
without adding seeds or submitting a candidate.

After [1050 setup](fresh1050-results.md#reproduction), run the
[driver](fresh1069.py) with a new scratch directory. Require the
prefixes above, all zero errors and singleton sets. Append replay
to check existing cached traces.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/fresh1069.py "$D" "$D/cache1069"
~~~

## Next check 1070

Use the four previously saved non-native quarter-sample timing
views of 10500101 and 10500102. First require exact reconstruction
of each stock payload against the pinned decoded bytes. Compare
original intersection, symmetric intersection and full half feedback.
Require four exact singletons with zero wrong or ambiguous sets.
Then test dependence on common evidence using bounded coded erasures
on saved native traces. Do not infer independent gains from timing views.

# 1079 · One coherent traceback restores a wrong rival

December 29 · Sindri · P0 I22 Playback · Preliminary [intersection check](transient1078-results.md#next-check-1079).
Replace only rolling decisions with terminal traceback in each
of 14 projections per trace. [Driver](end1079.py).

| Inputs | Changed projections | Rolling intersection errors | Terminal intersection errors |
|---|---:|---|---|
| Native 10500102 | 1/14 | 0 | 0 and 7 |
| Native 10500101 | 0/14 | 0 | 0 |
| 10690101 and 10690102 noise | 0/28 | 0 each | 0 each |
| Same two intact | 0/28 | 0 each | 0 each |

On 10500102 only 01 changes, from eight errors to seven.
The exact word remains available in every set. Requiring a unique
choice would leave one unresolved. Full half feedback is exact on
both paths for all six inputs. Reject a general benefit from replacing
rolling projection decisions. No new deliveries, independent
confirmation or evidence about the actual EOM verdict.

After [1050](fresh1050-results.md#reproduction) and
[1069](fresh1069-results.md), require exact counts.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/end1079.py "$D/cache1050" "$D/cache1069"
~~~

## Next check 1080

On native 10500102 compare the restored rival to truth on each
unmodified stock, full half and full quarter input. Split costs
by repeat and report clipping effects. Test whether half feedback
favors truth in every repeat before clipping. Hold choices fixed.

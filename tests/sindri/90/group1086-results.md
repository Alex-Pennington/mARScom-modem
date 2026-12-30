# 1086 · The eight wrong releases resolve together on the saved trace

December 30 · Sindri · P0 I22 Playback · Preliminary [forced-cost test](gap1085-results.md#next-check-1086).
At full strength on 10500102 with half feedback, omit repeat 1
before clipping and compare against intact half feedback. Positive
gaps favor truth. The [driver](group1086.py) verifies every winning
prefix against both constrained costs for the seven remaining bits.
The first row is carried from [1085](gap1085-results.md).

| Bit | Release step | Gap at release without repeat 1 | At 677 | Terminal | Full control at release |
|---|---:|---:|---:|---:|---:|
| 632 | 666 | −24 | 28 | 28 | 368 |
| 633 | 667 | −24 | 4 | 4 | 290 |
| 636 | 670 | −80 | 88 | 224 | 498 |
| 637 | 671 | −52 | 88 | 224 | 686 |
| 638 | 672 | −20 | 88 | 224 | 758 |
| 639 | 673 | −18 | 88 | 224 | 750 |
| 641 | 675 | −44 | 88 | 224 | 684 |
| 642 | 676 | −44 | 88 | 224 | 744 |

All eight decisions have strict wrong preference at release on
the deletion. All last disagree with truth at 676, then stay correct
from 677. No ties from release to end. Full controls stay exact.
These errors share a prefix history. They do not establish eight
independent events or a benefit from delaying every decision.

After [1050 setup](fresh1050-results.md#reproduction) require all
costs, last wrong positions and empty tie lists exactly.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/group1086.py "$D/cache1050"
~~~

## Next check 1087

Compare the actual best prefix at 676 with the ancestor of the
winner at 677 and the terminal prefix. Determine if one path
switch explains all eight bits, whether it changes any previously
correct bits and whether any rolling decisions were never part
of that earlier path. Require reconstruction at both steps,
same intact control, and no tuning or release changes.

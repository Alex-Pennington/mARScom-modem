# 716 · A gain path can be feasible and still choose the wrong labels

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c3d06c0e50001623ccc34e9d0aeb74c355b38377/SINDRI_BACKLOG.md)

**Reject both alternatives.** The [715](path715-results.md) inputs
are now retained diagnostics. Across 84 traces, 28 native wrong
deliveries and 56 exacts, excluding each target and then subtracting
neighbor contributions preserved every exact but left eight payloads
wrong and introduced five symbol errors. The 12 underlying seeds
and multiple dip depths do not support an independent rate estimate.

## Does a symbol bias its own gain?

[Compute incoming costs](omit716.py) from both directions for each
of the 71 gain states. Add the unity prior once at the target.
Omit only that observation's distance. Select the smallest minimizing
gain within 1e−12. Each position has its own estimate, so the resulting
sequence need not obey the original step constraint. Check against
complete refits at both ends and indices 87, 99 and 226. Restoring
the observation must give a constant optimum across positions.

| Group | Model | Wrong bits | Full corrections | Exact losses | Newly wrong symbols |
|---|---|---:|---:|---:|---:|
|712|Omit|6|5/9|0/19|3|
|712|Omit + neighbors|2|8/9|0/19|0|
|713|Omit|2|7/9|0/19|1|
|713|Omit + neighbors|3|7/9|0/19|2|
|715|Omit|4|6/10|0/18|2|
|715|Omit + neighbors|4|6/10|0/18|3|

No short tail changed. At 7120104/.90 index 226 the estimate moved
from .94 to .97 and restored label 49. At the three deeper dips
neighbor cancellation was also needed there. At 7150102/.82 and
.74 index 87 both variants still produced 15 instead of 14.
At 7150104/.74 index 99 both still produced 41 instead of 43.
Cancellation newly broke 7150104/.82 at 99 and 7130102/.75 at 106.
At 7130102/.75 it also undid the repair at 91. Self-influence only
explains part of the observed damage.

## Is the correct path possible?

Intersect [positive scale bounds](ray713.py) with the grid. Check
every state by direct nearest-point slicing against intact labels.
Propagate reachable states from left to right with moves of at most
two grid steps. Score payload positions only. Two blocks have no path.

* 7130103/.65 has the known impossible sign at 126.
* 7150102/.74 has an admissible gain at every individual position.
  Label 14 at 87 requires gain at least 0.888097009 and label 44 at
  88 requires at most 0.857088447. Even continuously the gap is
  0.031008562. On the grid the bounds are .89 and .85.

[Check all pairs](jump716.py) by dividing the difference between
the first lower and second upper bound by index distance. The largest
required change is at 87–88. An explicit witness takes the maximum
over all lower grid bounds diminished by four steps per position of
distance. Reslicing verifies every target on that block. These bounds
use intact labels only for diagnosis.

As an exploratory alternative, widen the blind [715](path715.py) fit
to .04 while retaining its cost. Cross-check the original traceback
at .02. At .04 both 87 and 88 still select .75. The group counts with
and without cancellation match 715, including one exact loss on 712.
Wider steps alone fail. Next check whether a shared phase offset can
resolve these geometric conflicts without introducing any new errors.
All tests are offline on the first block. No EOM decision was changed.

## Reproduction

Use the retained [715 outputs and setup](path715-results.md#reproduction).

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/omit716.py" . "$d/res712" "$d/hold713" "$d/hold715"
python3 -B "$p/jump716.py" . "$d/res712" "$d/hold713" "$d/hold715"
```

Require exact counts and bounds within 1e−8. Totals are in table
order plus changed short tail symbols. The extra feasibility vector
counts impossible blocks, individually impossible positive scales and
positions with no grid solution. Omission detail rows list input,
index, prior and omitted gains, target, native, 715 combined, omitted
and omitted combined labels.

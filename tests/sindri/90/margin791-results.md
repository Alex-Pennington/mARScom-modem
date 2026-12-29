# 791 · More traceback fixes the noisy ramp but leaves an accepted wrong step

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/df097df5ea4978c2723546255343628e3d28efae/SINDRI_BACKLOG.md)

**Reject delayed traceback alone.** On stock observations from
[790](noise790-results.md), the lowest-cost path through 1980 input
bits clears both accepted file payloads and the stream ramp. The
accepted stream step still has four wrong bits in record 10,
including three newly wrong, with EOM at 1920. Another 180 inputs
do not fix it. Offline counterfactual only. No acceptance change.

For each specified bit, subtract the minimum cost of any path
through truth from the minimum through its opposite. Negative
means the wrong bit is preferred. Start at state zero and allow
any final state. Costs are raw decoder units, not probabilities.
The first horizon is k + 35 inputs for zero-based bit k. The other
two horizons are block boundaries at 1980 and 2160 inputs.

| Accepted seed 7900202 | Bit | At decision | At 1980 | At 2160 | Payload errors stock → 1980 → 2160 |
|---|---:|---:|---:|---:|---|
| Ramp file | 1835 | −39 | 255 | 255 | 1 → 0 → 0 |
| Ramp stream | 1835 | −46 | 282 | 282 | 4 → 0 → 0 |
| Step file | 1850 | −20 | 14 | 14 | 8 → 0 → 0 |
| Step stream | 1850 | −51 | −18 | −18 | 12 → 4 → 4 |

The four full/dip controls stayed exact with marker at 1920 and
positive margins at both positions on both paths. No path at
either boundary changed bits before 1800. On rejected 7900201,
the step retained 18 file and 40 stream errors at both boundaries,
with 1 and 10 introduced respectively. The ramp retained 45 then
40 errors on each path, with 6 then 7 introduced. The later ramp
path recovered the marker while still wrong. Keep rejects excluded.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/margin791.py . ../cluster783
```

[Driver](margin791.py) reproduces the eight noisier inputs. The
diagnosis used their already captured soft observations. Require
identity of the 2126 native decisions with fixed traceback, the
table and the stated controls. After seed, arm and two acceptance
flags read file then stream groups. Each contains two tuples of
stock error indicator and three margins at bits 1835 and 1850,
then two tuples of payload errors, newly wrong bits, prior changes
and marker for the full survivor at 1980 and 2160. Compare margins
to survivor decisions except for ties.

Next isolate the persistent step discrepancy by applying the
[785](scale785-results.md) block substitution to the noisy cases
and decomposing the sign and magnitude contributions. Use the
file scale for diagnosis only. Retain the earlier interval replay
as a separate comparator.

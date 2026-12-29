# 717 · Are the two gain conflicts consistent with a common phase error?

December 28 · Sindri · I23 · Preliminary Linux x86_64 · [Frozen test](https://github.com/Alex-Pennington/mARScom-modem/blob/958679a24424fcbdc1325b9465b3653ef515acec/SINDRI_BACKLOG.md)

**Reject the blind rule.** One phase per block allows an exact choice
of gains on every retained block, including both [716 conflicts](omit716-results.md).
But minimizing the received-signal cost alone still fails on eleven blocks.
These are feasibility bounds for synthetic first-block samples. They
do not establish a physical phase offset or an end-to-end correction.

[Search](rotate717.py) from −6° to +6° inclusive in 0.1° steps.
Multiply each observation by exp(−iθ), then apply the [715](path715-results.md)
gain grid, transition limit and cost. Use exact nearest-neighbor queries
and propagate the minimum cost per angle and gain. Select the lowest final
cost across angles without using payload labels. Check both zero and selected
angles against explicit 715 traceback and direct 64-point slicing, including
cost agreement within 1e−10. Separately, use intact labels to propagate
reachable gain states that would keep every payload symbol correct.

| Seed / floor | Index | Feasible locally | Feasible for payload in block | Chosen | Target | Chosen labels |
|---|---|---|---|---:|---|---|
|7130103/.65|126|+1.7° to +6°|+1.7° to +2.4°|+0.1°|42|46|
|7150102/.74|87–88|−5.5° to −0.6°|−2.7° to −0.6°|−0.1°|14, 44|15, 44|

The other 82 blocks admitted a correct path both at zero and at the
chosen angle. The fit chose zero 48 times. All choices fell between
−0.2° and +0.3°. Only 7150104/.66 index 112 changed label relative
to the zero-phase fit, correcting 43 to 41. Index 110 remained wrong.

| Group | Native bit errors | Zero phase | Blind phase | Full corrections for both | Exact losses for both | Introduced symbol errors for both |
|---|---:|---:|---:|---:|---:|---:|
|712|123|7|7|5/9|1/19|4|
|713|184|2|2|7/9|0/19|1|
|715|210|5|4|6/10|0/18|2|

No short tail changed. The exact loss at 7120104/.90 index 226
persists. These 84 traces share 12 seeds. All are diagnostic reuse,
with no new receiver runs or EOM decisions. Next test whether any
phase selects an exact minimum-cost path on the eleven failures,
and whether voting protects exacts without leaving wrong payloads.

## Reproduction

Use [715 retained scratch outputs](path715-results.md#reproduction)
with SciPy 1.17.0, NumPy 2.3.5 and Python 3.12.16.

```sh
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/rotate717.py" . "$d/res712" "$d/hold713" "$d/hold715"
```

Require exact counts. Angles print in tenths of a degree. Summary
vectors give errors in bits, full corrections, exact losses, newly
wrong symbols and changed short tail symbols, first at zero then
at the chosen angle. The final triple counts infeasible blocks at
zero, across all angles and at the chosen angle.

# 718 · Would better phase selection be enough?

December 28 · Sindri · I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9fc5821401b0ce166655ae0f2d20e7a8360afe29/SINDRI_BACKLOG.md)

**No on this grid.** For six of eleven [717](rotate717-results.md)
failures every tested angle still yielded wrong labels under the
minimum-cost gain rule. This includes both geometric conflicts.
Even selecting angles with payload truth would leave these failures
with the tested tie handling. A blind vote changed no labels on any
of the 84 retained blocks. Reject.

[Trace](vote718.py) every minimum-cost path selected at the 121
angles on the eleven failures. Separately force the nearest point at
each symbol to equal the intact label by excluding incompatible
states. Trace the cheapest path satisfying that constraint, checking
all surviving paths by direct slicing and recomputing costs. The
feasible angle sets matched 717 exactly. Neither the labels nor the
constrained costs enter the vote.

| Seed / floor | Blind ° | Angles yielding exact unconstrained fit ° | Cheapest constrained ° | Cost above blind | Excess at same angle |
|---|---:|---|---:|---:|---:|
|7120102/.70|0.3|none|0.7|.03315222|.02620516|
|7120104/.90|−0.1|−2.2 to −0.7|−0.1|.00024972|.00024972|
|7120104/.85|−0.1|−1.6 to −1.4|−0.1|.00052625|.00052625|
|7120104/.80|−0.2|−2.3 to −2.1|−0.2|.00084462|.00084462|
|7120104/.70|0|none|0|.00162071|.00162071|
|7130101/.65|0|−2.4 to −1.0|0|.00416771|.00416771|
|7130103/.65|0.1|none|1.7|.10564539|.00483151|
|7150102/.82|0.2|−2.4 to −1.3|0.1|.01028637|.01025360|
|7150102/.74|−0.1|none|−0.6|.05136554|.04004531|
|7150104/.74|0.1|none|−0.1|.02959796|.02810865|
|7150104/.66|0.3|none|0.3|.01293787|.01293787|

The last column compares the constrained optimum against the
unconstrained fit at that same phase. Costs are summed over 256
symbols. They have no calibrated probability interpretation.

For each block take the 21 paths centered on the blind angle within
±1° at 0.1° spacing. Require eleven votes for a label, otherwise keep
the central label. Both rules leave 13 wrong bits, correct 18 of 28
wrong inputs, lose one of 56 exacts, introduce seven symbol errors
and leave all short tails unchanged. No EOM replay. Next check whether
decision-directed equalizer updates contribute to distortion on fresh
inputs. R12800 skips the second pass at the [pinned receiver](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166/third_party/m110b-appc/src/appc_rx.cpp#L1991).

## Reproduction

Use the [717 setup](rotate717-results.md#reproduction). Retain the
717 standard output as a scratch file for the selected angles.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/rotate717.py" . "$d/res712" "$d/hold713" "$d/hold715" > "$d/rotate717"
python3 -B "$p/vote718.py" . "$d/rotate717" "$d/res712" "$d/hold713" "$d/hold715"
```

Expect the counts above and costs within 1e−7. Printed angles use
tenths of a degree. Summary vectors follow 717 with blind then vote.

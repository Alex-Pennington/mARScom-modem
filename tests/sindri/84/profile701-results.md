# 701 · No linear separator for these 150L phase measurements

December 28 · Sindri · [P0 I15 scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ac5f10e5efdbe1b749e3314a44378a2742c04e70/SINDRI_BACKLOG.md) · Preliminary Linux x86_64 stream evidence

**Reject phase-window selection.** With 48-sample turns, a short gain
dip put two valid 300-byte probe splits below the reversal cutoff.
Changing sign would corrupt 685 of the first 686 bits on both. This
was isolated replay. No receiver decisions changed.

## Test

[Measure](profile701.py) the carrier-corrected lag-four complex product
over 80 samples centered at each of the 492 joins from [699](direction699-results.md).
Repeat 160 samples to either side. Sum products and divide by summed
magnitudes separately for each direction and each window. Compare the
center to the mean of the two interiors. The two scores are mean absolute
imaginary change and mean signed real decrease across the two directions.
The six complex means also give 12 coordinates without this reduction.
Use the first 487,016 samples (10.147 s at 48 kHz), before the observed
first release at 15.040 s. Join times are known from synthesis.

For a native 4/0 vote, predict reversal if the imaginary score is below
0.05. This exploratory cutoff separated the four sustained and 16 split
arms in 699 and 700 including both winding patterns. Applying the same
test to all 168 retained inputs flagged 54/54 wrong and **42/114 exact**.
The false flags included 16 of 24 splits in 698, all 12 in 682 and
all eight in 697. Keep all 42 offset-zero controls outside selection.

## Independent payloads

Same [698 generation](timing698-results.md) with 48-sample transitions
and a matched gain dip five samples after each boundary on half the arms.
Two disjoint seeds 7010101 and 7010102. Across 16 streams, no extensions.
Native and instrumented bytes agreed.

| Arm | Exact deliveries | Predicted reversal | Imaginary score |
|---|---:|---:|---:|
| Intact | 4/4 | 0 | 0.0243–0.0437 |
| Sustained | 0/4 | 4 | 0.0243–0.0437 |
| Data split | 4/4 | 0 | 0.0966–0.1474 |
| Probe split without dip | 2/2 | 0 | 0.0773–0.0875 |
| Probe split with dip | 2/2 | 2 | 0.0238–0.0333 |

All four sustained arms passed two blocks before finish and accepted
explicit false endings at 100 bytes. Opposite sign corrected their
replayed prefixes only. These related cases with inverse markers are
counterexamples, not rate estimates. No I16 missing-marker inference.

## Can reweighting rescue this test?

[Exact check](check701.py) restricts the saved set to the 126 eligible
4/0 rows. Each listed group admits strictly positive weights summing to
one per class. The weighted means of exact and wrong observations are
identical in every tested coordinate. Any affine score has identical
weighted means there too, so no single threshold with a fixed tie rule
can classify that group perfectly. The groups within each test share
no rows. They can share payloads.

- For the two scores, 16 disjoint groups imply at least 16 errors.
- For the 12 real and imaginary coordinates, four disjoint groups imply
  at least four errors.

Linear programming located the groups. The checker solves each system
again using rational arithmetic on the logged decimal features. These
are lower bounds for these two feature sets separately. They do not
cover nonlinear decisions, different windows or arbitrary waveforms.

## Reproduction

Reuse [700 tools and retained directories](noise700-results.md#reproduce)
and preserve this order for the zero-based 4/0 indices.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
set -- "$d/timing" "$d/held" "$d/turns" "$d/slow" "$d/split" "$d/noisy" "$d/edge" "$d/notch" "$d/signed" "$d/angle" "$d/shape"
python3 -B "$p/profile701.py" saved "$@" > "$d/s701"
python3 -B "$p/profile701.py" fresh "$d/r652/stock" "$d/state" "$d/mid" > "$d/f701"
python3 -IB "$p/check701.py" "$d/s701" "$d/f701"
```

Expect counts by (exact, flagged) of 54, 72, 42 for (0,1), (1,0),
(1,1) on saved inputs and 4, 10, 2 on fresh. Require positive exact
solutions with zero residuals. Next test whether the six startup code
positions in [648](majority648-results.md) retain independent support
across their repetitions in the saved PCM-derived blocks. Keep crossed
and erased controls. No integration or Pi candidate.

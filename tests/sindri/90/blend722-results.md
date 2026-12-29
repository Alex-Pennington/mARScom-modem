# 722 · Opposite tap errors and the limit of averaging

December 28 · Sindri · Preliminary Linux x86_64 · I23 P0 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/8bfbcea23c65c220525c01783d56229dbdd0f3ce/SINDRI_BACKLOG.md)

**Reject the equal blend.** It restored the four lost [721 controls](receiver721-results.md)
but missed one bit on 7220104/.60 symbol 90. Deep dips also defeat
the entire family of convex blends. All measurements are offline
first-block decisions. There was no new candidate receiver delivery.

## Where the errors start

Reacquire only 7210104 with [719 state copies](shadow719.py).
All eight PCM and stock payload digests matched 721. At symbol 18
the native decision 14 changes to 15 with frozen taps, before gain
tracking. Freezing phase too still gives 15. Freezing only phase
keeps 14. The fitted gains 1 and .99 leave the split intact.
At undipped 7190104 symbol 197 the opposite holds. Native gives 56,
frozen taps restore 40. [Average](blend722.py) the two complex
observations after independent 715 normalization and slice once.
Both targets are then correct.

| Group | Inputs | Native wrong bits | Blend wrong bits | Full corrections | Exact losses | New symbol errors |
|---|---:|---:|---:|---:|---:|---:|
|719 retained|28|223|0|13|0|0|
|720 retained|28|324|0|14|0|0|
|7210104 paired|7|105|0|3|0|0|
|722 fresh|28|427|1|11|0|0|
|7210104 zero floor|1|142|68|0|0|0|
|722 fresh zero floor|4|568|278|0|0|0|

No changed short tail. The four disjoint 722 seeds used full,
quarter level, short and .90/.80/.65/.60 plus separate .00 stress.
Matched file and stream returned EOM. On 7220102 the short exact
and zero-floor wrong had clean=false, preserved separately in the
[checker](check719.py). All other results had clean=true. Use direct
native slicing and point separation checks to avoid the unrelated
712 local-fit gain assumption that fails on stress. Rechecking
719 and 720 retained their counts.

## Can a different weight work?

For normalized observations a and b, set z = a + w(b−a) for
0 ≤ w ≤ 1. [Intersect](bounds722.py) the linear inequalities
|z−target|² ≤ |z−rival|² for all 63 alternatives, verifying interior
witnesses by direct slicing. Truth is used only after the blind trial.

Across 91 inputs excluding zero floor, the common interval has lower
bound .510151588 (7220104/.60 index 90) and upper .924945881
(7210104/low index 18). A retrospectively selected two-thirds
fixed-tap weight restores every payload symbol here. This selection
needs disjoint testing. Across five zero-floor inputs, 151 individual
payload positions have no usable interval. Even a different weight
per symbol cannot fix these cases. Keep severe damage open and test
gain saturation as a diagnostic separately from recovery.

## Reproduction

Use retained [719](shadow719-results.md) and [720](hold720-results.md)
scratch files. With 719 prerequisites run

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/blend722.py" . "$job" > "$d/blend722"
python3 -B "$p/blend722.py" --check . "$d/shadow719" "$d/hold720" "$d/blend722"
python3 -B "$p/bounds722.py" . "$d/shadow719" "$d/hold720" "$d/blend722"
```

Expect exact counts and bounds within 1e−8. Summary vectors use
719 scoring, ordered native, normalized adaptive, normalized fixed
taps and equal blend. Do not count paths or repeated seed conditions
as independent evidence.

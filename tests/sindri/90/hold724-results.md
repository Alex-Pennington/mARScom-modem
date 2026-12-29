# 724 · A saturated gain flags both recovered and damaged blocks

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/dbdcc3dbc1f0763eb1cf41922ed13d656cdaefe3/SINDRI_BACKLOG.md)

**Reject the blend for unrestricted use.** The [723](hold723-results.md)
flag caught all eight remaining wrong payloads, but it also flagged
four of the eight exact recoveries. All 12 native exacts survived and
no short tail changed. The blend introduced one wrong symbol in a
damaged block. This is first-block scoring, with no EOM recomputation,
delivery veto or production change.

[Four disjoint seeds](hold724.py) kept both gain estimators and the
two-thirds fixed-tap weight unchanged. Stock file and stream matched
on all 28 captures with EOM and the expected length. Twelve of the
16 wrong messages were clean. On 7240102 the full and low controls
and all four dips reported clean=false. Keep those events in scoring.

| Dip floor | Native wrong bits | Blend wrong bits | Corrected / wrong | Flagged blocks | Wrong symbols outside saturation |
|---|---:|---:|---:|---:|---:|
|.50|258|0|4/4|0|0|
|.45|292|0|4/4|4|0|
|.40|332|8|0/4|4|1|
|.30|400|64|0/4|4|9|

Each seed supplied full, quarter-level and short controls and four
dips. Count paired paths once. The four seeds and shared draws within
seed cannot establish an error rate. [Localize](local724.py) decisions
using the gain traces. Of 53 residual symbols, 43 coincided with either
gain reaching .50, 29 with the adaptive fit and 36 with the fixed-tap
fit. All .45 inputs touched .50 for four or five positions and recovered.
No unflagged residual occurred. Six of the eight residual blocks had
native clean status.

On 7240104/.30, the last saturated position was 96. At 145 both raw
branches chose the correct label 45. After dividing by .92 and .98
they chose 37 and 45, and the blend chose 37. A block-level flag
cannot identify which decisions to keep. Next test whether allowing
lower gains improves recovery and whether preserving raw agreement
near unity prevents that error without discarding other corrections.

## Reproduction

Use [719 prerequisites](shadow719-results.md#reproduction) with a new
scratch file. Python 3.12, NumPy and the pinned scratch receiver.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/hold724.py" . "$job" > "$d/hold724"
python3 -B "$p/hold724.py" --check . "$d/hold724"
python3 -B "$p/local724.py" . "$d/hold724"
```

Require exact counts. The first summary uses the [723 scoring order](hold723-results.md#reproduction).
The second lists residual symbols, residuals at either lower limit,
unflagged residual blocks, flagged exact outputs and residual symbols
at the adaptive and fixed limits separately.

# 1002 · All five exact rolling fits damage their paired controls

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4967d7adf0ac13ad516947b76ff177c4f831c5ab/SINDRI_STATUS.md)

**Preliminary · reject the tested fits.** Among 723 first
terminal fits using the correct answer, five also recover the
rolling payload. All five turn their matched exact rolling control
wrong. None preserves both rolling payloads. This describes the
tested weights only. It does not exclude other fits at these splits.

| 9680101 timing | Placements | Terminal fits | Strict exclusions | Unresolved | Target rolling exact | Control terminal exact | Control rolling exact |
|---|---:|---:|---:|---:|---:|---:|---:|
| zero | 400 | 363 | 3 | 34 | 2 | 42 | 4 |
| +0.25 | 400 | 360 | 4 | 36 | 3 | 51 | 4 |

Control counts use just the terminal fits for the corresponding
target. At splits (642,691) and (643,691) both timings gain the
target but damage 11 control bits each. At (640,687) positive delay
gains the target but damages 23 control bits. These are correlated
placements on two synthetic seeds, not independent trials or
production changes. No EOM decision was made.

Each timing has its own pool of re-encoded rivals. Across the
[400 eligible pairs](block1001-results.md) per timing, the first
positive full-path gap is checked with the independent trellis.
Strict exclusions require a negative integer bound. Of 70 open
combinations, 58 lack integer confirmation of the solver bound
and 12 retain a proposal after rounding or search limits. Keep
these open for an exact check using only the reported indices.

## Reproduction

Use [993 setup](cone993-results.md#reproduction). Keep the log
outside Git. The summary reads a saved log without replay.

```sh
LOG=$(mktemp)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/pairs1002.py "$HELD" "$REPEATS" > "$LOG"
python3 -B tests/sindri/90/pairs1002.py summary "$LOG"
```

[Driver](pairs1002.py) uses total 960 and exterior 80. Require the
table on the tested solver. Freeze a separate terminal transfer
diagnostic from the zero-delay fits preserving both control outputs.
Maximize the smaller terminal gap, breaking ties by earlier splits.
This selects (634,692), gaps 1506 and 6842, with **28 target
rolling errors**. The integer vector is (233,0,209,0,62,71,34,21,
75,60,75,120,80). No tuning on fresh seeds. Reject if any control
is lost or a tested output remains wrong.

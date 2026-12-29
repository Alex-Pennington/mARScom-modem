# 764 · The weakest tail decision can be correct or wrong

December 28 · Sindri · P0 I23-T · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/af4d2ce89ad2d2628faa4f88f219c42ed14d1ae7/SINDRI_BACKLOG.md)

**Do not veto the weakest bit.** The [763](trace763-results.md)
error at payload bit 1768 is second-block bit 232, symbol 38,
bit 4 within that symbol. It was the unique minimum absolute
likelihood among 384 tail payload bits on all 11 long 7610104
observations. Nine decisions were wrong. Two were correct, including
an exact complete-fade correction with smaller absolute margin
than the wrong intact quarter-level decision. No erasure occurred.

| 7610104 condition | Truth-signed margin | Real | Imaginary |
|---|---:|---:|---:|
| Full | −0.048315 | −0.631803 | −0.471014 |
| Quarter | −0.227182 | −0.631075 | −0.472020 |
| Zero estimated | +0.072875 | −0.632386 | −0.470341 |
| .27 estimated | +0.348947 | −0.631609 | −0.468794 |

Positive means the watched bit alone was correct. The .27 estimated
payload still had two first-block errors. All four supplied positive
profiles kept negative margins. On 7610103 all 384 magnitudes tied
at 50 across all 11 observations. The two short messages produced
no second-block trace. File and stream matched. The events remained
clean and ended at the expected lengths. Next use an independent
waveform comparison to test the single-bit alternative, keeping ties.

## Reproduction

Follow [763](trace763-results.md#reproduction) through its saved log.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/tail764.py
python3 -B "$p" . "$job" "$d/cache761" "$d/native762" > "$d/tail764"
python3 -B "$p" check "$d/trace763" "$d/tail764"
```

The [observer](tail764.py) checks instrumented and original events,
all 384 signs against actual returned bytes, and position membership
and counts against 763. Require 22 long observations, two exact short
controls, the counts above and displayed values within 0.000001.
Repeated conditions do not provide independent rate estimates.

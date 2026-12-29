# 762 · Correct fade detection still leaves clean wrong payloads

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0e74330396c1f01f9f1ecd44cf8d12e8166a2ed0/SINDRI_BACKLOG.md)

**Reject.** Out of 20 [761 fades](flat761-results.md), 14 payloads
became exact and six remained wrong with clean EOM. No exact payloads
were lost and no new whole payload became wrong. The outputs introduced
19 errors on bits previously correct. File and stream matched for
every event. All markers and clean flags were preserved.

| Four per condition | Stock → fitted exact | Stock → fitted wrong bits | Introduced |
|---|---:|---:|---:|
| Full | 3 → 3 | 1 → 1 | 0 |
| Low | 3 → 3 | 1 → 1 | 0 |
| Short | 4 → 4 | 0 → 0 | 0 |
| Zero | 0 → 4 | 525 → 0 | 0 |
| .015 | 0 → 2 | 519 → 17 | 12 |
| .045 | 0 → 2 | 516 → 7 | 3 |
| .12 | 0 → 3 | 492 → 6 | 3 |
| .27 | 0 → 3 | 428 → 2 | 1 |

On the six failures, supplying the true center restored two, supplying
the minimum restored one and supplying both restored two. Both 7610103
failures resolved with exact timing. 7610104 remained one bit wrong
on all four positive dips with both parameters supplied. Its full and
quarter-level stock controls had one error each despite clean status.
Trace positions before attributing these to the same mechanism as
[7190104](shadow719-results.md). This is a small repeated-measures
diagnostic with no application verdict or receiver qualification.

## Reproduction

Follow [761](flat761-results.md#reproduction) through cache generation.
Apply direct inversion at positive estimates and [740](fit740-results.md)
at zero. Keep detector negatives unchanged.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/native762.py
python3 -B "$p" . "$job" "$d/cache761" > "$d/native762"
python3 -B "$p" check "$d/native762"
```

The [driver](native762.py) requires all 32 pairs and three attribution
checks per failed fade. Rows give inputs, stock and fitted exacts,
gains, losses, stock and final clean wrongs, stock and final bit errors,
introduced errors and clean changes. Require the table and diagnostic
counts above. Keep logs outside Git.

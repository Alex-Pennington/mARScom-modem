# 790 · Shared wrong bits at the true marker under stronger noise

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1037bf7d531d48d51122d3abd9e30c07510cf6ba/SINDRI_BACKLOG.md)

**Preliminary. Retain full replay as the comparator.** On two new
payloads at sigma 9000 and +3900 ms, correcting only double hits
again tied the frozen replay. Correcting only single hits also
sufficed on three turns. Double-hit correction was therefore
unnecessary on those three. The remaining ramp still had 12 errors
including 9 newly wrong bits with a correct marker after single-hit
changes alone. Reject that substitution.

| Seed | Turn | File / stream bytes | Both accepted | File / stream wrong bits | Shared | Double / single / full replay errors |
|---|---|---|---|---|---:|---|
| 7900201 | step | 240 / 270 | no | 41 / 43 | 38 | 0 / 0 / 0 |
| 7900201 | ramp | 270 / 270 | no | 46 / 46 | 46 | 0 / 12 / 0 |
| 7900202 | step | 240 / 240 | yes | 8 / 12 | 8 | 0 / 0 / 0 |
| 7900202 | ramp | 240 / 240 | yes | 1 / 4 | 1 | 0 / 0 / 0 |

Shared counts intersect the two stock error sets against the first
1920 truth bits. All 240-byte rows had correct EOM, all 270-byte
outputs lacked it. On 7900202 record 10 passed both wrong streams.
The file ramp missed only bit 1835 (zero based), also wrong on
stream. Stock bytes differ between paths on both accepted turns.
Agreement on an individual bit is insufficient.

The four intact/dip inputs passed exactly. Frozen replay and double-hit
ablation produced EOM 1920 and zero prefix errors on all eight.
No prior edits, wrong passing payload records after replay, new errors
or exact losses for either. Only one independent payload accounts for
both accepted repairs. Preserve both 7900201 rejects and keep their
12-record streams outside #95. No new delivery rule, timing test or
incremental benefit over the existing shadow.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/noise790.py . ../cluster783
```

[Driver](noise790.py) combines [786](late786-results.md) native checks
with [789](copies789-results.md) ablations. After seed and arm read
file acceptance, length, EOM and errors, then 786 and 789 fields,
then prior edit count and wrong passing indices for each isolated
change, shared count and first shared index. For overlap intersect the indices at which the two native
dumps differ from the generated payload, LSB first. Require all eight
rows, table and controls. Next isolate the first shared decision and
its competing path through the native traceback horizon.

# 720 · Keep phase tracking with frozen taps

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a1a8626c628632e7188a80137e717441ecfdcbe2/SINDRI_BACKLOG.md)

**Advance fixed taps with phase tracking to a scratch receiver test.**
Reject freezing both. On four [disjoint seeds](hold720.py), all
28 stock inputs produced clean EOM and matched across file and stream.
All 12 full, quarter-level and short controls were exact. The 16 dips
produced 14 wrong messages with 324 first-block errors. Each input
was checked against transmitter XOR positions using the [719 observer](shadow719-results.md).

| State with 715 gain | Wrong bits | Full corrections / 14 | Exact losses / 14 | Introduced wrong symbols | Changed short tail symbols |
|---|---:|---:|---:|---:|---:|
|Adaptive|2|13|0|0|0|
|Fixed taps|0|14|0|0|0|
|Fixed phase|11|12|0|7|0|
|Fixed taps and phase|0|14|0|0|1|

The adaptive fit left two bits wrong on 7200104/.60. The last
variant changed symbol 254 of 7200104/short beyond the 960-bit
payload. This violates tail preservation even though the payload
remained exact. No actual EOM change was measured in the copies.
Without gain tracking, fixed taps increased errors to 444.

The four seeds are independent of 719 but floors within seed share
the input. No claim about field rates or delivered gains. Next
test the integrated scratch receiver on the previous hard cases and
independent inputs, including the original full-depth survey dip.
Reject residual wrong deliveries or changed endpoints and valid losses.

## Reproduction

Use [719 setup](shadow719-results.md#reproduction) and a new scratch file.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/hold720.py" . "$job" > "$d/hold720"
python3 -B "$p/hold720.py" --check . "$d/hold720"
```

Require exact counts. The second vector per state gives the table columns.

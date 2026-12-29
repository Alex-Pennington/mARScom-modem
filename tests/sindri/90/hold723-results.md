# 723 · Gain saturation separates the extremes on four fresh seeds

December 28 · Sindri · Preliminary Linux x86_64 · P0 I23 · [Frozen test](https://github.com/Alex-Pennington/mARScom-modem/blob/a7b0166d7c0bdac64d3d7dc56f5bf2f03f62ded0/SINDRI_BACKLOG.md)

**Reject unrestricted recovery.** The [two-thirds weight](blend722-results.md)
removed 524 bit errors across 14 wrong first blocks on 28 nonzero-floor
and control inputs. The 14 exacts stayed exact. All four zero-floor
blocks still had wrong bits, even though the native receiver reported
clean EOM on both paths. Neither a veto nor a modified delivery was
tested. No claim of a safe receiver change.

[Capture](hold723.py) 7230101–104 with the [719 observer](shadow719-results.md).
Use the original adaptive and frozen-tap copies, both with phase
tracking. Normalize each by its own [715 fit](path715-results.md).
Slice one third adaptive plus two thirds fixed. Flag a block if either
gain reaches .50 at any of 256 positions. Evaluate separately against
the transmitted bits. File and streaming results matched for all
32 stock inputs. Count each pair once.

| Seed | Native errors at .85 / .70 / .60 / .55 | Lowest fitted gain on those dips | Zero-floor native → blend errors | Positions touching .50 at zero floor |
|---|---|---:|---:|---:|
|7230101|0 / 21 / 46 / 58|.59|137 → 69|37|
|7230102|2 / 37 / 52 / 55|.58|140 → 70|20|
|7230103|0 / 26 / 41 / 43|.59|116 → 54|26|
|7230104|1 / 27 / 48 / 67|.58|129 → 62|23|

Full, quarter-level and short controls were exact for all four seeds.
No new wrong symbols or changed short tails. Zero-floor errors fell
from 522 to 255, with all four remaining wrongs flagged. No flags
among the other 28 inputs. The diagnostic says nothing yet about the
gap between .00 and .55. Floors within seed are dependent. A flag
does not prove irrecoverability and the clean bit alone is insufficient.

Next hold the blend and flag fixed on disjoint intermediate floors.
Reject any unflagged wrong, lost exact or changed ending. Count flags
on inputs that the blend would have recovered. Require integrated
receiver testing including the [721 losses](receiver721-results.md)
before considering ARM validation.

## Reproduction

Use [719 setup](shadow719-results.md#reproduction) and a new scratch file.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/hold723.py" . "$job" > "$d/hold723"
python3 -B "$p/hold723.py" --check . "$d/hold723"
```

Require exact counts and gains within 1e−8. Summary vectors report
inputs, native wrong messages, native wrong bits, blend wrong bits,
full corrections, exact losses, introduced symbol errors, changed
tail symbols, flagged inputs, flagged native exacts, unflagged
residual messages and native then residual wrong messages among
stock clean events.

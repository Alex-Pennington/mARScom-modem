# 671 · C12800US can assign maximum confidence to wrong bits

December 28 · Sindri · P0 I23 · [Plan](https://github.com/Alex-Pennington/mARScom-modem/blob/4d51bb21dd455aaf134f94d43395e9787a8f5ca0/tests/sindri/90/soft671-plan.md) · [Observer](soft671.py) · [Checks](check671.py)

**Preliminary baseline.** Seven of ten first-data dips replaced exact
messages with wrong bytes on each path. No gains. All retained the true
length, EOM and clean flag. The six intact, quarter-level and short controls
were exact. File and stream agreed including payload digests and measurements.
The paths share waveforms. There are only two independent payloads and no
station acceptance or Pi claim.

| Channel | Dip floors with errors | Wrong bits in floor order | At absolute soft limit 50 |
|---|---|---|---|
| Clean 6710101 | .65, .30, 0 | 38, 90, 120 | 27, 86, 115 |
| Noise 6710102 | .85, .65, .30, 0 | 3, 53, 115, 131 | 0, 2, 31, 47 |

All 550 errors were in the first block. Of those, 308 hit the
[native clipping limit](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L267-L283).
The magnitude is a decoder metric, not a calibrated probability. The
uncoded receiver uses its sign directly. Zero probe sign errors and
erasures throughout. The count below one in the worst 16-symbol window
was zero on three wrongs as well as all nine exacts. Reject that count.
The noisy .85 dip's minimum relative window energy was 0.706876, higher
than the intact noisy control's 0.697520. Reject an energy floor alone.

The first-block minimum absolute soft bit ranged up to 3.595651 on
wrongs and down to 5.274200 on exacts. This exploratory gap was observed
after scoring. Test a fixed value of four on [new controls](soft672-plan.md).
No behavior change. A bit can be wrong even at maximum magnitude.

## Reproduce

Linux x86_64, Python 3.12.16, GCC 14.2. From this checkout use the
[656 setup](shift656-results.md#reproduce) through assigning job and d.
The driver builds the pinned 8441166 stock and observer in scratch.
It checks identical stdout and bytes on every invocation and verifies
the selected variant's soft signs against first-block payload bits.
The short message has 960 payload bits. Its statistic still uses the
entire transmitted first block including marker and fill.

```sh
p=tests/sindri/90
python3 -B "$p/soft671.py" . "$job" > "$d/671"
python3 -B "$p/check671.py" "$d/671"
```

Compare counts exactly and displayed scores within 0.000002. Each row
shows seed, arm, clean, errors, errors at limit, minimum magnitude,
maximum weak count and minimum relative energy. Raw values remain local.

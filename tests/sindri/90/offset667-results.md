# 667 · D12L phase onset inside and outside the mini-probe

December 28 · Sindri · I21 open · [Plan](https://github.com/Alex-Pennington/mARScom-modem/blob/f6d7ef883e4aa4d73cb93ac86ad5e5317392b54f/tests/sindri/90/offset667-plan.md)
· [Driver and checker](offset667.py)

**Preliminary.** Across two new payload draws, one probe-crossing ramp
replaced an exact dip with a wrong message on each path. Neither delayed
ramp did. All four dips, two intact and two short controls per path were
exact. No extensions. All file and stream events agreed on the checked
fields. Each had sync, correct WID and checksum, one equalized block and
the exact EOM position (1920 bits full, 960 short). The checksum covers
WID. The outcome is a receiver event, without a station verdict or Pi claim.

| Seed | Start at 8 kHz | Ramp errors | Ramp / dip re-encode agreement | First differing timing index and delta |
|---|---:|---:|---:|---:|
| 6670201 | 31766 | 0 | 0.988683 / 0.997325 | 20, +0.346748 |
| 6670202 | 31766 | 4 at bytes 188–189 | 0.988639 / 0.997325 | 20, +0.346657 |
| 6670201 | 32406 | 0 | 0.994401 / 0.998741 | 22, −0.000261 |
| 6670202 | 32406 | 0 | 0.994363 / 0.998736 | 22, −0.000262 |

Index zero starts at 37280.7225 internal samples at 48 kHz. [WID 12](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/m110d/appd_tables.h#L144)
uses 360 data and 24 probe symbols. Probe 20 nominally spans input samples
31813.45–31893.45. The delayed 400-sample interval ends at 32806, before
probe 21 starts at 33093.45. Timing matched through 21 to seven printed
decimals on both delayed pairs. Deltas are ramp minus dip at 48 kHz.
Direct overlap remains plausible. Neither two exact delayed results nor
timing association proves necessity. The residual phase reversal persists
into later probes. The fading channel varies over the shift.

**Secondary check.** Reject minimum re-encode agreement and probe quality
as joint sufficient gates. The exact 6670201 crossing scored 0.988682726
and 0.914136096. The retained [656](shift656-results.md) seed 6560202 at
shift −1280 scored higher on both (0.988905165 and 0.914237942) with three
wrong bits. Any pair of lower bounds retaining that exact also passes the
wrong. No threshold search or decoder change. Next isolate phase and
tracking on paired fixed-gain turns with an equal envelope. Keep D11/12
noise outcomes separate. Require zero wrongs and no valid losses.

## Reproduce

Use the [656 environment and pinned checkout](shift656-results.md#reproduce)
on Linux x86_64 with Python 3.12.16 and GCC 14.2. From the research root,
with `job` and `d` from that setup, run only the following for the new inputs.

```sh
p=tests/sindri/90/offset667.py
python3 -B "$p" . "$job" > "$d/667.jsonl"
python3 -B "$p" --check "$d/667.jsonl"
```

The checker requires 24 records from 12 waveforms and compares both paths.
Compare integers exactly and displayed scores and timing to 0.000001.
For the secondary comparison read the whole ramp event's agree and quality
fields in both saved traces for the named seeds and shifts. 656 was reused.

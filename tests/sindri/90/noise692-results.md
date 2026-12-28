# 692 · Stronger noise and shifted 300S turns

December 28 · Sindri · P0 I22 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ab2065bdac0754c04123c4dcf2f7daa6ef61c368/SINDRI_STATUS.md)

**Preliminary. Keep the replay isolated.** On 16 fresh inputs the
[691 selector](agreement691-results.md) cleared all 136 wrong decisions
through bit 865, introduced no wrong bits and changed no prior record.
None of eight intact and dip controls triggered. However, all eight phase
changes triggered, including two ramps accepted exactly on both paths.
Those two actions changed soft inputs but no decided bits. The strict
no-action condition fails if applied to all valid messages. A receiver
cannot assume the observation window or treat detection as proof of error.

## Paired observations

The [driver](noise692.py) uses four disjoint seeds and Gaussian sigma
9000 before clipping. The delay is relative to the 36% waveform turn.
All file and streaming results returned 240 bytes with sequence EOM.
All intact and dip controls were accepted exactly. Against paired dips,
the stock stream lost six accepted exacts, four to wrong acceptance and
two to rejection. File lost five, three to wrong acceptance and two to
rejection. No gains. Each seed has its own delay. Repeated arms are
dependent, and the sample cannot establish a rate.

| Seed suffix / delay | Step errors stream/file | Ramp errors stream/file | Step interval | Ramp interval |
|---|---:|---:|---|---|
| 101 / 0 ms | 16/16 rejected | 0/0 | [498,658) | [533,735) |
| 102 / 75 ms | 2/0 | 0/0 | [580,773) | [619,830) |
| 103 / 125 ms | 2/2 | 38/39 | [640,838) | [680,851) |
| 104 / 175 ms | 62/62 rejected | 16/11 | [700,871) | [741,885) |

The 104 step passed record 3 with correct bytes and failed record 4.
Only the stock outputs are delivery results. Replay used the block 3
release snapshot and stopped before the true end. The 102 step file
must remain exact. No receiver patch, Pi inference or gain claim.

## Reproduction

Use the [690 setup](joint690-results.md#reproduction) in a new scratch
directory. Run from the research checkout.

```sh
python3 -B "$p/noise692.py" . "$job" > "$d/692"
python3 -B "$p/check692.py" "$d/692"
```

The [checker](check692.py) also repeats the 80 small exhaustive scoring
checks. Expect the table exactly. Columns are seed, arm, current pass,
score, interval, action, native errors, residuals by region, introduced
and changed bits, then stream and file tuples of stock acceptance, errors,
sequence and bytes. Test equivalent optima before choosing an action.

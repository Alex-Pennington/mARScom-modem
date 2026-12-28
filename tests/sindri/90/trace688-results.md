# 688 · Blind 300S replay at block release

December 28 · Sindri · P0 I22 · [Frozen diagnostic](https://github.com/Alex-Pennington/mARScom-modem/blob/6484312987c9c038db079a5aed9d2cb64a9e8f34/SINDRI_STATUS.md)

**Preliminary. Continue boundary testing.** The observer identified all
six wrong passes and two wrong rejects. It took no action on eight
exact controls. Replaying the first 900 trellis steps removed all 126
wrong decisions in the target records. No other decided bit changed.
This is an isolated shadow of one known affected block, with no changes
to emitted bytes, acceptance, EOM processing, later state or file decoding.
It establishes neither an implementation gain nor safe delivery.

## Paired stock results

Four new payloads, common phase timing, synthetic x86_64. Each stream
and file returned 240 bytes and sequence EOM. All four intact and four
dip arms delivered exactly per path. Against their respective dips the
steps cost four accepted exacts and ramps another four on each path,
zero gains. Six accepted wrong, two rejected wrong. Arms share seeds
and waveforms, so they do not provide independent rate estimates.

| Seed | Channel | Step stream/file errors | Ramp stream/file errors | Step interval | Ramp interval |
|---|---|---:|---:|---|---|
| 6880101 | Clean | 18/10 | 27/15 | [502,624) | [542,656) |
| 6880102 | Noise | 19/19 rejected | 8/1 | [501,644) | [530,646) |
| 6880103 | Clean | 14/9 | 11/5 | [499,631) | [533,660) |
| 6880104 | Noise | 19/12 rejected | 10/5 | [500,657) | [531,711) |

## Test and limitations

The [temporary observer](trace688.py) re-encodes actual decided bits at
block 3 release and interleaves their signs. It chooses the minimum signed
sum interval in transmission order with the earliest endpoints breaking
ties. Only after selection does it require length at least 90 of 720.
It reverses signs in wide arithmetic before adding repeats and limiting.
An untouched replay matched all 866 native decisions on every input.
The second replay uses the same native 35-step traceback with the changed
metrics, without flushing. No reference payload enters either replay.

The [checker](check688.py) reconstructs the orientation independently
after decoding. It scores bits 536–719 (bytes 67–89) and separately
counts any changes outside that record. Two ramps already had positive
fixed-boundary margins (+20 and +5) before replay despite 8 and 11 wrong
decisions. The post-replay margins for the eight changes were 563–887.
Use actual decisions as the criterion. All controls selected empty intervals.

Use [687 prerequisites](interval687-results.md#reproduction), including
the same job pin, with a fresh scratch directory outside Git.

```sh
python3 -B "$p/trace688.py" . "$job" > "$d/688"
python3 -B "$p/check688.py" "$d/688"
```

Expect 16 verified rows. Columns give seed, arm, pass, interval bounds,
action, native and alternate local margins, native and alternate record
errors, outside errors and outside changes, then stream and file tuples
of acceptance, wrong bits, sequence and bytes. Counts and intervals must
match exactly. Before receiver integration, vary event timing and check
for changes to earlier releases and unresolved errors in the next block.

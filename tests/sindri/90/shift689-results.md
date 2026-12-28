# 689 · The single-block 300S interval misses wrong releases at the boundary

December 28 · Sindri · P0 I22 · Preliminary · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/fae42ba328a8ab7db5242ebf72d73fbb13158132/SINDRI_STATUS.md)

**Reject the single-block rule.** With the turn 150 ms later, bit 719
passed wrong on both step and ramp at a block margin of +36.25 dB.
Both streams rejected at finish. At +100 ms the ramp passed 18 wrong
bits in the following block and delivered a wrong payload with true EOM.
The [688](trace688-results.md) interval ended at the block edge in all
three misses. All three selected intervals were shorter than 90.

## Paired evidence

One fresh clean seed per offset. Each seed has its own intact, dip, step
and ramp. The [driver](shift689.py) moves the actual waveform change at
48 kHz, leaving the original segment hashes split at the surveyed positions.
The local job verifier checks row consistency and parent prefixes. It does
not certify timing. The shifts and payloads are confounded across rows.
Do not estimate a transition threshold or a population rate.

| Seed suffix and delay | Change | Stock stream errors, record 3 + 4 | Interval | Shadow residuals | Stock file errors | Final acceptance, both |
|---|---|---:|---|---:|---:|---|
| 101 +25 ms | Step | 19 + 0 | [520,655) | 0 | 18 | Yes |
| 101 +25 ms | Ramp | 14 + 0 | [562,711) | 0 | 8 | Yes |
| 102 +100 ms | Step | 18 + 2 | [622,714) | 0 | 0 | Yes |
| 102 +100 ms | Ramp | 0 + 18 | [657,720) | 18 | 8 | Yes |
| 103 +150 ms | Step | 1 + 51 | [678,720) | 52 | 43 | No |
| 103 +150 ms | Ramp | 1 + 57 | [700,720) | 58 | 51 | No |

Both paths returned 240 bytes with sequence EOM. Relative to paired
dips, streaming lost 6/6 accepted exacts and file lost 5/6, no gains.
Four wrong final streams and three wrong files were accepted. Keep the
exact 6890102 step file as a control. Six intact and dip inputs were
accepted exactly on both paths and never triggered the observer.
On the 6890102 step the shadow changed bits 721 and 723 as well as the
18 errors in the current record. Replacing just the current bytes would
leave a corrupt delivery. No shadow changed prior bits.

## Reproduction

Use the [688 environment](trace688-results.md) and output outside Git.

```sh
python3 -B "$p/shift689.py" . "$job" > "$d/689"
python3 -B "$p/check689.py" "$d/689"
```

The [checker](check689.py) uses a separate survivor-word implementation
of the finite traceback. It checks the two combined blocks against the
input history, exact native interval and all changed bit positions.
Output gives seed, arm, current pass, bounds, action, error counts before
and after (prior, record 3, remaining decisions through 865), changes
outside record 3, stream and file tuples of acceptance, wrong bits, EOM
sequence and length. Expect the table exactly. No modified delivery,
candidate, cluster repeat or timing claim. Test a joint interval across
the boundary using only evidence available when record 3 is created.

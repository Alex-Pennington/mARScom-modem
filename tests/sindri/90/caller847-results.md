# 847 · Eight excess bytes reach the caller before finish

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5bc65f614122a2eca39ae1eda20ca16b3c13166f/SINDRI_STATUS.md) · [ARM context](report845.md)

**A final verdict alone is too late for the block caller.** With
unmodified TX and RX engines at 7277795, stock delivered record 10
through take_blocks at input sample 412800 (8.600 s) on fresh/0
step. It passed. Its last eight bytes exceeded the intended 239.
The next 23 came at finish. File and stream bytes each matched
their [846](overrun846-results.md) counterparts exactly. Fresh/13
also emitted the record but marked it failed. This measures input
position, without any claim about wall time or application behavior.

| 300S signal | Input samples | Bytes before finish | Last early record passes | Final bytes | Sequence EOM | File and stream accept |
|---|---:|---:|---|---:|---|---|
| fresh/0 step | 446640 | 247 | yes | 270 | no | yes |
| fresh/13 step | 446640 | 247 | no | 270 | no | no |
| 269 unmarked | 446640 | 247 | yes | 270 | no | yes |
| 270 unmarked | 475440 | 270 | yes | 292 | no | yes |
| 270 marked | 475440 | 270 | yes | 270 | yes | yes |

The planned 270-byte unmarked control produced 292 bytes. The
[encoder](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110-modem/src/modem/m110a_codec.h#L243-L287)
adds six termination bits and pads to 180-bit blocks. All 270
payload bytes were exact, followed by 22 zero bytes. A derived
269-byte control fits in twelve blocks including the tail. It
returned its exact prefix plus one zero and released record 10 at
the same sample as fresh/0. Seed 8470101 is disjoint from the
replays. The three controls share a payload prefix. Length, timing,
success and sequence flags alone cannot separate these inputs.
Reject blanket refusal of unmarked signals. I16 framing remains open.

## Reproduction

Use [846 setup](overrun846-results.md#reproduction) and run

```sh
bash "$p/caller847.sh" "$d/build847"
python3 -B "$p/caller847.py" "$d/build847" "$d/build846"
```

The [build](caller847.sh) modifies test callers only. The [checker](caller847.py)
requires replay PCM hashes, early record identity, final bytes and
flags, and exact unmarked prefixes with the predicted padding. Require
the table exactly. Next check whether corrected marker evidence exists
before the first excess bytes without disturbing intentional tails.

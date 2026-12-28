# 704 · Filtering leaves the six-position 150L errors intact

December 28 · Sindri · Preliminary I24 · Linux x86_64 stream only · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/35576d6244db5c2c3203c00cabe00a2ce6221c1c/SINDRI_BACKLOG.md)

**Reject the hypothesis that removing out-of-band edges with this
filter prevents the wrong accepts.** Both six-position errors persisted.
A gate on equal path metrics would also discard a correct stream.

[Generate](band704.py) two new random 300-byte payloads without inverse
markers. Use [703](distance703-results.md)'s nested phase changes at
bit 2 on seed 7040101 and bit 102 on 7040102. Each changed coded
position covers four data symbols of 20 samples each. Compare raw
and centered 257-tap Hamming FIR 300–3300 Hz at 48 kHz. Apply the
filter after the changes, then scale by half and round to int16.
The raw arms also use half scale. The mute arm zeros the same 24
symbol intervals as the six-position change before filtering.

| Arm | Exact / 2 | Wrong bit indices by seed | Half cost difference |
|---|---:|---|---:|
| Raw intact | 2 | none, none | 1270 |
| Raw six | 0 | 2, 102 | −254 |
| Filtered intact | 2 | none, none | 1270 |
| Filtered four | 2 | none, none | 254 |
| Filtered five | 1 | 2 and 5, none | 0 |
| Filtered six | 0 | 2, 102 | −254 |
| Filtered mute | 2 | none, none | 1270 |

Cost compares the one-bit competitor with truth using the ten combined
metrics. Negative favors the competitor. The tied five-position arms
had target and target+3 bits (0,1) and (0,0), respectively. Both
outcomes matched the independent 703 codec control. A tie gate would
lose the second and miss both filtered six-position errors. The mute
controls have unsaturated sums of 5,014 and 4,994 before combining
versus 5,080 intact, but the ten combined signs and magnitudes match.

All 14 streams accepted exactly 300 bytes with explicit EOM and reported
40.00 dB minimum block quality. Five passed wrong data in the first
90 bytes at 15.040 input seconds before finish. Against corresponding
intact arms, five exact losses and no gains or extensions. Comparing
six-position raw to filtered directly, zero changed outcomes and both
still wrong. No fallback or production change. Two related groups of
synthetic impairments, no independent rate, conformance or Pi inference.
The finite filter does not guarantee ideal band limitation.

## Reproduction

Reuse the [679 stream tools](state679-results.md#reproduction), 652 TX
and [703 reader](distance703-results.md#reproduction) in a common scratch
root. The stream driver skips recording. No old panel reruns needed if
built. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, GCC 14.2.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/band704.py" "$d/r652/stock" "$d/state" "$d/distance703" "$d/band" > "$d/b704"
python3 -B "$p/check704.py" "$d/band" "$d/distance703"
```

[Checker](check704.py) independently rebuilds positions, checks the PCM
by FFT convolution within 0.500001 sample units, matches native blocks,
sequence end and error coordinates, and verifies the first-block replay.
Expect the table exactly. Next pair a six-position fault with a four-position
change on its one-bit neighbor. Compare the complete combined metrics
and determine whether waveform evidence before quantization distinguishes
them without reference bytes.
